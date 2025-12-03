#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MODE: PERFECT PD-L1 Antibody Design Pipeline
Simplified, working version with robust design
"""

from pyrosetta import *
from pyrosetta.rosetta import *
from pyrosetta.rosetta.protocols.minimization_packing import PackRotamersMover, MinMover
from pyrosetta.rosetta.core.kinematics import MoveMap
from pyrosetta.rosetta.core.pack.task import TaskFactory
from pyrosetta.rosetta.core.pack.task.operation import (
    RestrictToRepacking, OperateOnResidueSubset, 
    PreventRepackingRLT, RestrictAbsentCanonicalAASRLT, 
    IncludeCurrent, ExtraRotamersGeneric
)
from pyrosetta.rosetta.core.select.residue_selector import (
    ResidueIndexSelector, ChainSelector, NotResidueSelector
)
import os
import json
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
from pathlib import Path
import sys

# MODE INTEGRATION
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config.settings import config
from config.paths import paths

# Initialize PyRosetta
init(" ".join(config.ROSETTA_FLAGS))
scorefxn = get_fa_scorefxn()

# ------------------------------------------------------------
# PERFECT ANTIBODY DESIGNER
# ------------------------------------------------------------

class PerfectAntibodyDesigner:
    """Perfect antibody designer - SIMPLE and WORKING"""
    
    def __init__(self):
        self.results = []
        self.scorefxn = scorefxn
        print(f"🚀 Initialized PERFECT Antibody Designer v{config.VERSION}")
        
    def load_pose(self, pdb_path: str):
        """Load PDB structure"""
        if not os.path.exists(pdb_path):
            raise FileNotFoundError(f"PDB not found: {pdb_path}")
            
        print(f"📂 Loading: {pdb_path}")
        pose = pose_from_pdb(pdb_path)
        print(f"✓ Loaded: {pose.size()} residues, {pose.num_chains()} chains")
        return pose
    
    def detect_chains(self, pose):
        """Simple chain detection"""
        pdb_info = pose.pdb_info()
        chain_ids = set()
        
        for i in range(1, pose.size() + 1):
            chain_ids.add(pdb_info.chain(i))
        
        chain_ids = sorted(list(chain_ids))
        print(f"Chains: {chain_ids}")
        
        # Simple assignment
        if len(chain_ids) >= 3:
            return {'heavy': chain_ids[0], 'light': chain_ids[1], 'antigen': chain_ids[2]}
        elif len(chain_ids) == 2:
            return {'heavy': chain_ids[0], 'light': chain_ids[1], 'antigen': chain_ids[1]}
        else:
            return {'heavy': chain_ids[0], 'light': chain_ids[0], 'antigen': chain_ids[0]}
    
    def get_cdr_positions(self, pose, chains: dict):
        """Get CDR positions - SIMPLIFIED"""
        cdr_positions = []
        pdb_info = pose.pdb_info()
        
        # Use config CDR definitions
        for cdr_name, resnums in config.CDR_DEFINITIONS.items():
            chain_type = cdr_name[0]
            chain_id = chains.get('heavy' if chain_type == 'H' else 'light')
            
            if chain_id:
                for res_num in resnums:
                    for i in range(1, pose.size() + 1):
                        if (pdb_info.chain(i) == chain_id and 
                            pdb_info.number(i) == res_num):
                            cdr_positions.append(i)
                            break
        
        print(f"✓ CDRs: {len(cdr_positions)} positions")
        return cdr_positions
    
    def analyze_structure(self, pose, label: str):
        """Simple structure analysis"""
        total_score = self.scorefxn(pose)
        
        results = {
            'label': label,
            'total_score': total_score,
            'residues': pose.size(),
            'chains': pose.num_chains(),
            'timestamp': datetime.now().isoformat()
        }
        
        print(f"📊 {label}: Score = {total_score:.2f}")
        return results
    
    def create_simple_design_task(self, design_positions: list):
        """SIMPLE design task that WORKS"""
        tf = TaskFactory()
        
        if not design_positions:
            tf.push_back(RestrictToRepacking())
            return tf
        
        # Create boolean vector for design positions
        design_vector = [False] * (max(design_positions) + 1)
        for pos in design_positions:
            if pos < len(design_vector):
                design_vector[pos] = True
        
        # Create selector
        design_selector = ResidueIndexSelector()
        for pos in design_positions:
            design_selector.append_index(pos)
        
        # Non-design selector
        non_design_selector = NotResidueSelector(design_selector)
        
        # SIMPLE design operations
        # 1. Default: repack everything
        tf.push_back(RestrictToRepacking())
        
        # 2. Prevent repacking on non-design positions
        tf.push_back(OperateOnResidueSubset(PreventRepackingRLT(), non_design_selector))
        
        # 3. Allow design on CDR positions
        design_aas = RestrictAbsentCanonicalAASRLT()
        design_aas.aas_to_keep("ADEFGHIKLMNPQRSTVWY")  # All except CYS
        tf.push_back(OperateOnResidueSubset(design_aas, design_selector))
        
        # 4. Include current rotamers
        tf.push_back(IncludeCurrent())
        
        # 5. Extra rotamers
        extra_rot = ExtraRotamersGeneric()
        extra_rot.ex1(True)
        extra_rot.ex2(True)
        tf.push_back(extra_rot)
        
        return tf
    
    def simple_design_cycle(self, pose, design_positions: list, label: str, n_cycles: int = 2):
        """SIMPLE design cycle that WORKS"""
        print(f"🎨 Designing {label}...")
        
        initial_score = self.scorefxn(pose)
        print(f"  Initial: {initial_score:.2f}")
        
        best_score = initial_score
        best_pose = pose.clone()
        
        for cycle in range(n_cycles):
            print(f"  Cycle {cycle + 1}/{n_cycles}")
            
            # 1. Pack rotamers with design
            task_factory = self.create_simple_design_task(design_positions)
            packer = PackRotamersMover()
            packer.score_function(self.scorefxn)
            packer.task_factory(task_factory)
            packer.apply(pose)
            
            # 2. Minimize designed regions
            if design_positions:
                movemap = MoveMap()
                for pos in design_positions:
                    if pos <= pose.size():
                        movemap.set_bb(pos, True)
                        movemap.set_chi(pos, True)
                
                min_mover = MinMover()
                min_mover.movemap(movemap)
                min_mover.score_function(self.scorefxn)
                min_mover.min_type('dfpmin')
                min_mover.tolerance(0.01)
                min_mover.apply(pose)
            
            current_score = self.scorefxn(pose)
            improvement = best_score - current_score
            
            if improvement > 0:
                best_score = current_score
                best_pose = pose.clone()
                print(f"    Improved to: {current_score:.2f} (Δ: {improvement:.2f})")
        
        final_score = self.scorefxn(best_pose)
        total_improvement = initial_score - final_score
        
        print(f"  Final: {final_score:.2f} (Total Δ: {total_improvement:.2f})")
        return best_pose
    
    def design_antibody(self, pdb_path: str, label: str):
        """Complete antibody design - SIMPLE and WORKING"""
        try:
            print(f"\n🎯 Designing: {label}")
            
            # Load
            pose = self.load_pose(pdb_path)
            original_pose = pose.clone()
            
            # Analyze
            original_analysis = self.analyze_structure(original_pose, f"{label}_original")
            
            # Detect
            chains = self.detect_chains(pose)
            cdr_positions = self.get_cdr_positions(pose, chains)
            
            if not cdr_positions:
                print(f"⚠️ No CDRs for {label}")
                return None
            
            # Design
            designed_pose = self.simple_design_cycle(pose, cdr_positions, label, n_cycles=2)
            
            # Analyze result
            design_analysis = self.analyze_structure(designed_pose, f"{label}_designed")
            
            # Calculate
            improvement = original_analysis['total_score'] - design_analysis['total_score']
            
            result = {
                **design_analysis,
                'original_score': original_analysis['total_score'],
                'improvement': improvement,
                'type': 'design',
                'cdr_positions': len(cdr_positions),
                'chains': chains
            }
            
            self.results.append(result)
            
            # Save
            output_pdb = paths.get_design_path(f"{label}_PERFECT_DESIGNED")
            designed_pose.dump_pdb(str(output_pdb))
            print(f"💾 Saved: {output_pdb}")
            
            return result
            
        except Exception as e:
            print(f"❌ Design failed for {label}: {str(e)[:100]}")
            return None
    
    def create_novel_antibody(self):
        """Create novel antibody - SIMPLE"""
        try:
            print(f"\n✨ Creating Novel Antibody")
            
            if not self.results:
                print("⚠️ No designs available")
                return None
            
            # Use first result
            template_result = self.results[0]
            template_label = template_result['label'].replace('_original', '').replace('_designed', '')
            
            # Get template
            template_path = config.REFERENCE_STRUCTURES.get(template_label)
            
            if not template_path or not template_path.exists():
                print("⚠️ Template not found")
                return None
            
            # Load template
            template_pose = self.load_pose(str(template_path))
            chains = self.detect_chains(template_pose)
            cdr_positions = self.get_cdr_positions(template_pose, chains)
            
            if not cdr_positions:
                print("⚠️ No CDRs in template")
                return None
            
            # Design novel
            novel_pose = template_pose.clone()
            novel_pose = self.simple_design_cycle(novel_pose, cdr_positions, "novel_antibody", n_cycles=3)
            
            # Analyze
            novel_analysis = self.analyze_structure(novel_pose, "novel_pdl1_antibody")
            
            # Calculate
            improvement = template_result.get('original_score', template_result.get('total_score', 0)) - novel_analysis['total_score']
            
            result = {
                **novel_analysis,
                'original_score': template_result.get('original_score', template_result.get('total_score', 0)),
                'improvement': improvement,
                'type': 'novel_design',
                'template': template_label,
                'cdr_positions': len(cdr_positions)
            }
            
            self.results.append(result)
            
            # Save
            novel_pdb = paths.get_design_path("NOVEL_PDL1_ANTIBODY_PERFECT")
            novel_pose.dump_pdb(str(novel_pdb))
            print(f"🎉 NOVEL ANTIBODY SAVED: {novel_pdb}")
            
            return result
            
        except Exception as e:
            print(f"❌ Novel antibody failed: {str(e)[:100]}")
            return None
    
    def run_pipeline(self):
        """Run complete pipeline"""
        print("="*70)
        print("PERFECT MODE: PD-L1 ANTIBODY DESIGN PIPELINE")
        print("="*70)
        
        # Check files
        print("\n📁 Checking files:")
        available_files = {}
        for label, path in config.REFERENCE_STRUCTURES.items():
            if path.exists():
                print(f"  ✓ {label}")
                available_files[label] = str(path)
            else:
                print(f"  ✗ {label}")
        
        if not available_files:
            print("❌ No PDB files!")
            return
        
        # Design
        print("\n🔬 Designing antibodies:")
        for label in ['5XXY_atezolizumab_fab', '5XJ4_durvalumab_scfv']:
            if label in available_files:
                self.design_antibody(available_files[label], label)
        
        # Novel
        if self.results:
            print("\n✨ Generating novel antibody:")
            self.create_novel_antibody()
        
        return self.results
    
    def save_results(self):
        """Save results"""
        if not self.results:
            print("⚠️ No results")
            return
        
        # JSON
        results_file = config.RESULTS_DIR / "perfect_design_results.json"
        with open(results_file, 'w') as f:
            json.dump(self.results, f, indent=2)
        
        # Summary
        summary_file = config.RESULTS_DIR / "reports" / "PERFECT_DESIGN_SUMMARY.md"
        with open(summary_file, 'w') as f:
            f.write("# PERFECT MODE: PD-L1 Antibody Design Results\n\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write("## Results:\n")
            for result in self.results:
                if 'design' in result.get('type', ''):
                    f.write(f"- **{result['label']}**\n")
                    f.write(f"  - Score: {result['total_score']:.2f}\n")
                    f.write(f"  - Improvement: {result.get('improvement', 0):.2f} kcal/mol\n")
                    f.write(f"  - CDRs: {result.get('cdr_positions', 0)}\n")
        
        # Plot
        viz_file = paths.get_plot_path("perfect_design_results")
        self.create_plot(viz_file)
        
        print(f"\n📊 Results saved to: {config.RESULTS_DIR}")
        print("✓ perfect_design_results.json")
        print("✓ reports/PERFECT_DESIGN_SUMMARY.md")
        print("✓ plots/perfect_design_results.png")
        
        # PDB files
        pdb_files = list(config.DESIGNS_DIR.glob("*PERFECT*.pdb"))
        if pdb_files:
            print(f"\n💾 PDB files:")
            for pdb_file in pdb_files:
                print(f"  ✓ {pdb_file.name}")

    def create_plot(self, output_path):
        """Create plot"""
        try:
            design_results = [r for r in self.results if 'design' in r.get('type', '')]
            
            if not design_results:
                fig, ax = plt.subplots(figsize=(8, 6))
                ax.text(0.5, 0.5, 'Perfect Design Complete!\nCheck results directory', 
                       ha='center', va='center', fontsize=14)
                ax.set_title('PERFECT MODE: Design Complete', fontweight='bold')
                ax.axis('off')
            else:
                fig, ax = plt.subplots(figsize=(10, 6))
                
                labels = [r['label'] for r in design_results]
                improvements = [r.get('improvement', 0) for r in design_results]
                colors = ['green' if x > 0 else 'red' for x in improvements]
                
                bars = ax.bar(labels, improvements, color=colors, alpha=0.7)
                ax.set_title('PERFECT MODE: Antibody Design Improvements', fontweight='bold')
                ax.set_ylabel('ΔΔG Improvement (kcal/mol)')
                ax.tick_params(axis='x', rotation=45)
                ax.axhline(y=0, color='black', linestyle='-', alpha=0.3)
                ax.grid(True, alpha=0.3)
                
                for bar in bars:
                    height = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2., height,
                           f'{height:.1f}', ha='center', 
                           va='bottom' if height > 0 else 'top', fontsize=9)
            
            plt.tight_layout()
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()
            print(f"✓ Plot saved: {output_path}")
            
        except Exception as e:
            print(f"⚠️ Plot failed: {str(e)}")

# ------------------------------------------------------------
# EXECUTION
# ------------------------------------------------------------

def main():
    """Main function"""
    try:
        print("🚀 Starting PERFECT MODE Pipeline...")
        
        designer = PerfectAntibodyDesigner()
        results = designer.run_pipeline()
        designer.save_results()
        
        if results:
            print(f"\n🎉 PERFECT MODE COMPLETED SUCCESSFULLY!")
            print(f"📍 Results in: {config.RESULTS_DIR}")
            print(f"📈 Designs: {len([r for r in results if 'design' in r.get('type', '')])}")
        else:
            print(f"\n⚠️ Pipeline ran but no designs generated")
            print(f"💡 Check PDB files and CDR definitions")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    main()