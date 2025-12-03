"""
Analysis of antibody embeddings
"""

import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import sys

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import config, paths

try:
    from sklearn.decomposition import PCA
    from sklearn.manifold import TSNE
    from sklearn.cluster import KMeans, DBSCAN
    from sklearn.metrics import silhouette_score
    import matplotlib.pyplot as plt
    import seaborn as sns
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("⚠️ scikit-learn not available for embedding analysis")

class EmbeddingAnalyzer:
    """Analyze antibody embeddings"""
    
    def __init__(self):
        if not SKLEARN_AVAILABLE:
            raise ImportError("scikit-learn required for embedding analysis")
        
        self.embeddings = {}
        self.analysis_results = {}
        print("✅ EmbeddingAnalyzer initialized")
    
    def load_embeddings(self, embeddings_dir: Path = None) -> Dict:
        """Load embeddings from JSON files"""
        if embeddings_dir is None:
            embeddings_dir = paths.ML_RESULTS
        
        embedding_files = list(embeddings_dir.glob("*_embeddings.json"))
        
        if not embedding_files:
            print("⚠️ No embedding files found")
            return {}
        
        print(f"Loading {len(embedding_files)} embedding files...")
        
        for emb_file in embedding_files:
            try:
                import json
                with open(emb_file, 'r') as f:
                    data = json.load(f)
                
                antibody_name = Path(emb_file).stem.replace('_embeddings', '')
                self.embeddings[antibody_name] = {
                    'embedding': np.array(data.get('combined_embedding', [])),
                    'chains': data.get('chains', []),
                    'chain_lengths': data.get('chain_lengths', {})
                }
                
                print(f"  ✅ {antibody_name}")
                
            except Exception as e:
                print(f"  ⚠️ Failed to load {emb_file}: {e}")
        
        print(f"Loaded {len(self.embeddings)} embeddings")
        return self.embeddings
    
    def analyze_embeddings(self) -> Dict:
        """Perform comprehensive embedding analysis"""
        if not self.embeddings:
            print("⚠️ No embeddings loaded")
            return {}
        
        print(f"\n🔬 Analyzing {len(self.embeddings)} embeddings...")
        
        # Extract embeddings matrix
        antibody_names = list(self.embeddings.keys())
        embeddings_matrix = np.array([self.embeddings[name]['embedding'] 
                                     for name in antibody_names])
        
        # Dimensionality reduction
        print("  Performing dimensionality reduction...")
        
        # PCA
        pca = PCA(n_components=min(10, len(embeddings_matrix)))
        pca_result = pca.fit_transform(embeddings_matrix)
        
        # t-SNE
        perplexity = min(5, len(embeddings_matrix) - 1)
        tsne = TSNE(n_components=2, perplexity=perplexity, random_state=42)
        tsne_result = tsne.fit_transform(embeddings_matrix)
        
        # Clustering
        print("  Performing clustering...")
        
        # K-means clustering
        n_clusters = min(5, len(embeddings_matrix))
        kmeans = KMeans(n_clusters=n_clusters, random_state=42)
        kmeans_labels = kmeans.fit_predict(embeddings_matrix)
        
        # Silhouette score
        silhouette = silhouette_score(embeddings_matrix, kmeans_labels)
        
        # DBSCAN clustering
        dbscan = DBSCAN(eps=0.5, min_samples=2)
        dbscan_labels = dbscan.fit_predict(embeddings_matrix)
        
        # Store results
        self.analysis_results = {
            'antibody_names': antibody_names,
            'embeddings_matrix': embeddings_matrix.tolist(),
            'pca_result': pca_result.tolist(),
            'tsne_result': tsne_result.tolist(),
            'kmeans_labels': kmeans_labels.tolist(),
            'dbscan_labels': dbscan_labels.tolist(),
            'pca_explained_variance': pca.explained_variance_ratio_.tolist(),
            'silhouette_score': silhouette,
            'n_clusters': n_clusters,
            'embedding_dim': embeddings_matrix.shape[1],
            'n_samples': embeddings_matrix.shape[0]
        }
        
        print(f"  PCA explained variance: {pca.explained_variance_ratio_[:3]}")
        print(f"  Silhouette score: {silhouette:.3f}")
        print(f"  Clusters identified: {len(set(kmeans_labels))}")
        
        return self.analysis_results
    
    def create_visualizations(self):
        """Create visualizations of embedding analysis"""
        if not self.analysis_results:
            print("⚠️ No analysis results available")
            return
        
        print("\n📊 Creating visualizations...")
        
        # Extract data
        antibody_names = self.analysis_results['antibody_names']
        pca_result = np.array(self.analysis_results['pca_result'])
        tsne_result = np.array(self.analysis_results['tsne_result'])
        kmeans_labels = np.array(self.analysis_results['kmeans_labels'])
        
        # Create figure with subplots
        fig = plt.figure(figsize=(15, 10))
        
        # 1. PCA plot
        ax1 = plt.subplot(2, 3, 1)
        scatter1 = ax1.scatter(pca_result[:, 0], pca_result[:, 1], 
                              c=kmeans_labels, cmap='tab10', alpha=0.7, s=50)
        for i, name in enumerate(antibody_names):
            ax1.annotate(name, (pca_result[i, 0], pca_result[i, 1]), 
                        fontsize=8, alpha=0.7)
        ax1.set_title('PCA of Antibody Embeddings')
        ax1.set_xlabel(f'PC1 ({self.analysis_results["pca_explained_variance"][0]*100:.1f}%)')
        ax1.set_ylabel(f'PC2 ({self.analysis_results["pca_explained_variance"][1]*100:.1f}%)')
        ax1.grid(True, alpha=0.3)
        
        # 2. t-SNE plot
        ax2 = plt.subplot(2, 3, 2)
        scatter2 = ax2.scatter(tsne_result[:, 0], tsne_result[:, 1], 
                              c=kmeans_labels, cmap='tab10', alpha=0.7, s=50)
        for i, name in enumerate(antibody_names):
            ax2.annotate(name, (tsne_result[i, 0], tsne_result[i, 1]), 
                        fontsize=8, alpha=0.7)
        ax2.set_title('t-SNE of Antibody Embeddings')
        ax2.set_xlabel('t-SNE1')
        ax2.set_ylabel('t-SNE2')
        ax2.grid(True, alpha=0.3)
        
        # 3. Explained variance
        ax3 = plt.subplot(2, 3, 3)
        explained_var = self.analysis_results['pca_explained_variance']
        ax3.plot(range(1, len(explained_var) + 1), explained_var, 'o-', linewidth=2)
        ax3.set_title('PCA Explained Variance')
        ax3.set_xlabel('Principal Component')
        ax3.set_ylabel('Explained Variance Ratio')
        ax3.grid(True, alpha=0.3)
        ax3.set_xticks(range(1, len(explained_var) + 1))
        
        # 4. Cluster distribution
        ax4 = plt.subplot(2, 3, 4)
        unique_labels, counts = np.unique(kmeans_labels, return_counts=True)
        bars = ax4.bar(unique_labels.astype(str), counts, alpha=0.7)
        ax4.set_title('Cluster Distribution')
        ax4.set_xlabel('Cluster')
        ax4.set_ylabel('Number of Antibodies')
        ax4.grid(True, alpha=0.3, axis='y')
        
        # Add count labels on bars
        for bar, count in zip(bars, counts):
            ax4.text(bar.get_x() + bar.get_width()/2, bar.get_height(),
                    str(count), ha='center', va='bottom')
        
        # 5. Heatmap of embeddings
        ax5 = plt.subplot(2, 3, 5)
        # Use first 50 dimensions for visualization
        embedding_sample = np.array(self.analysis_results['embeddings_matrix'])[:, :50]
        im = ax5.imshow(embedding_sample, aspect='auto', cmap='viridis')
        ax5.set_title('Embedding Heatmap (First 50 dims)')
        ax5.set_xlabel('Embedding Dimension')
        ax5.set_ylabel('Antibody')
        ax5.set_yticks(range(len(antibody_names)))
        ax5.set_yticklabels(antibody_names, fontsize=8)
        plt.colorbar(im, ax=ax5)
        
        # 6. Similarity matrix
        ax6 = plt.subplot(2, 3, 6)
        similarity_matrix = self.calculate_similarity_matrix()
        im2 = ax6.imshow(similarity_matrix, cmap='YlOrRd')
        ax6.set_title('Antibody Similarity Matrix')
        ax6.set_xlabel('Antibody')
        ax6.set_ylabel('Antibody')
        ax6.set_xticks(range(len(antibody_names)))
        ax6.set_yticks(range(len(antibody_names)))
        ax6.set_xticklabels(antibody_names, fontsize=8, rotation=45)
        ax6.set_yticklabels(antibody_names, fontsize=8)
        plt.colorbar(im2, ax=ax6)
        
        plt.suptitle('Antibody Embedding Analysis', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        # Save figure
        plot_path = paths.PLOTS_DIR / "embedding_analysis.png"
        plt.savefig(plot_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✅ Embedding visualizations saved: {plot_path}")
        
        # Save individual plots
        self.save_individual_plots()
        
        return plot_path
    
    def calculate_similarity_matrix(self) -> np.ndarray:
        """Calculate similarity matrix between embeddings"""
        embeddings_matrix = np.array(self.analysis_results['embeddings_matrix'])
        n_samples = embeddings_matrix.shape[0]
        
        similarity_matrix = np.zeros((n_samples, n_samples))
        
        for i in range(n_samples):
            for j in range(n_samples):
                # Cosine similarity
                emb_i = embeddings_matrix[i]
                emb_j = embeddings_matrix[j]
                
                similarity = np.dot(emb_i, emb_j) / (
                    np.linalg.norm(emb_i) * np.linalg.norm(emb_j)
                )
                similarity_matrix[i, j] = similarity
        
        return similarity_matrix
    
    def save_individual_plots(self):
        """Save individual analysis plots"""
        if not self.analysis_results:
            return
        
        # 1. Save PCA plot separately
        pca_result = np.array(self.analysis_results['pca_result'])
        kmeans_labels = np.array(self.analysis_results['kmeans_labels'])
        antibody_names = self.analysis_results['antibody_names']
        
        plt.figure(figsize=(10, 8))
        scatter = plt.scatter(pca_result[:, 0], pca_result[:, 1], 
                             c=kmeans_labels, cmap='tab10', alpha=0.7, s=100)
        for i, name in enumerate(antibody_names):
            plt.annotate(name, (pca_result[i, 0], pca_result[i, 1]), 
                        fontsize=9, alpha=0.8)
        plt.title('PCA of Antibody Embeddings', fontsize=14, fontweight='bold')
        plt.xlabel(f'PC1 ({self.analysis_results["pca_explained_variance"][0]*100:.1f}%)')
        plt.ylabel(f'PC2 ({self.analysis_results["pca_explained_variance"][1]*100:.1f}%)')
        plt.grid(True, alpha=0.3)
        plt.colorbar(scatter, label='Cluster')
        plt.tight_layout()
        
        pca_plot_path = paths.PLOTS_DIR / "embedding_pca.png"
        plt.savefig(pca_plot_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        # 2. Save t-SNE plot separately
        tsne_result = np.array(self.analysis_results['tsne_result'])
        
        plt.figure(figsize=(10, 8))
        scatter = plt.scatter(tsne_result[:, 0], tsne_result[:, 1], 
                             c=kmeans_labels, cmap='tab10', alpha=0.7, s=100)
        for i, name in enumerate(antibody_names):
            plt.annotate(name, (tsne_result[i, 0], tsne_result[i, 1]), 
                        fontsize=9, alpha=0.8)
        plt.title('t-SNE of Antibody Embeddings', fontsize=14, fontweight='bold')
        plt.xlabel('t-SNE1')
        plt.ylabel('t-SNE2')
        plt.grid(True, alpha=0.3)
        plt.colorbar(scatter, label='Cluster')
        plt.tight_layout()
        
        tsne_plot_path = paths.PLOTS_DIR / "embedding_tsne.png"
        plt.savefig(tsne_plot_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"  Individual plots saved:")
        print(f"    PCA: {pca_plot_path}")
        print(f"    t-SNE: {tsne_plot_path}")
    
    def save_analysis_results(self):
        """Save analysis results to files"""
        if not self.analysis_results:
            print("⚠️ No analysis results to save")
            return
        
        print("\n💾 Saving analysis results...")
        
        # Save JSON results
        import json
        results_file = paths.ML_RESULTS / "embedding_analysis_results.json"
        with open(results_file, 'w') as f:
            json.dump(self.analysis_results, f, indent=2)
        
        # Save CSV with antibody info
        antibody_data = []
        for i, name in enumerate(self.analysis_results['antibody_names']):
            antibody_data.append({
                'antibody': name,
                'cluster_kmeans': self.analysis_results['kmeans_labels'][i],
                'cluster_dbscan': self.analysis_results['dbscan_labels'][i],
                'pca_x': self.analysis_results['pca_result'][i][0],
                'pca_y': self.analysis_results['pca_result'][i][1],
                'tsne_x': self.analysis_results['tsne_result'][i][0],
                'tsne_y': self.analysis_results['tsne_result'][i][1]
            })
        
        df = pd.DataFrame(antibody_data)
        csv_file = paths.ML_RESULTS / "embedding_clusters.csv"
        df.to_csv(csv_file, index=False)
        
        print(f"✅ Analysis results saved:")
        print(f"  JSON: {results_file}")
        print(f"  CSV: {csv_file}")
        
        # Create report
        self.create_analysis_report()
        
        return results_file, csv_file
    
    def create_analysis_report(self):
        """Create analysis report"""
        if not self.analysis_results:
            return
        
        report_lines = [
            "# Antibody Embedding Analysis Report",
            "",
            "## Summary",
            "",
            f"- **Number of antibodies**: {self.analysis_results['n_samples']}",
            f"- **Embedding dimension**: {self.analysis_results['embedding_dim']}",
            f"- **Number of clusters (K-means)**: {self.analysis_results['n_clusters']}",
            f"- **Silhouette score**: {self.analysis_results['silhouette_score']:.3f}",
            "",
            "## Clusters",
            ""
        ]
        
        # Cluster information
        kmeans_labels = np.array(self.analysis_results['kmeans_labels'])
        antibody_names = self.analysis_results['antibody_names']
        
        unique_clusters = np.unique(kmeans_labels)
        for cluster in unique_clusters:
            cluster_indices = np.where(kmeans_labels == cluster)[0]
            cluster_antibodies = [antibody_names[i] for i in cluster_indices]
            
            report_lines.append(f"### Cluster {cluster}")
            report_lines.append(f"- **Size**: {len(cluster_antibodies)} antibodies")
            report_lines.append(f"- **Antibodies**: {', '.join(cluster_antibodies)}")
            report_lines.append("")
        
        # PCA information
        report_lines.append("## PCA Analysis")
        report_lines.append("")
        
        explained_var = self.analysis_results['pca_explained_variance']
        for i, var in enumerate(explained_var[:5]):
            report_lines.append(f"- **PC{i+1}**: {var*100:.1f}% variance explained")
        
        report_lines.append("")
        report_lines.append("## Visualizations")
        report_lines.append("")
        report_lines.append("Generated plots:")
        report_lines.append("- `embedding_analysis.png`: Comprehensive analysis")
        report_lines.append("- `embedding_pca.png`: PCA visualization")
        report_lines.append("- `embedding_tsne.png`: t-SNE visualization")
        
        # Save report
        report_path = paths.REPORTS_DIR / "EMBEDDING_ANALYSIS_REPORT.md"
        with open(report_path, 'w') as f:
            f.write('\n'.join(report_lines))
        
        print(f"📄 Analysis report saved: {report_path}")
        
        return report_path

def main():
    """Main function for standalone execution"""
    if not SKLEARN_AVAILABLE:
        print("❌ scikit-learn required for embedding analysis")
        return 1
    
    try:
        # Initialize analyzer
        analyzer = EmbeddingAnalyzer()
        
        # Load embeddings
        embeddings = analyzer.load_embeddings()
        
        if not embeddings:
            print("⚠️ No embeddings found. Generate embeddings first.")
            return 1
        
        # Analyze embeddings
        analysis_results = analyzer.analyze_embeddings()
        
        if analysis_results:
            # Create visualizations
            analyzer.create_visualizations()
            
            # Save results
            analyzer.save_analysis_results()
        
        return 0
        
    except Exception as e:
        print(f"❌ Embedding analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())