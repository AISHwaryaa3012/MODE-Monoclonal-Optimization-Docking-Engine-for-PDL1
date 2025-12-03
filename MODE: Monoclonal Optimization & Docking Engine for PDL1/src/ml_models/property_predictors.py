"""
Property predictors for antibody analysis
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
    from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import r2_score, mean_squared_error, accuracy_score
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("⚠️ scikit-learn not available for property prediction")

class PropertyPredictor:
    """Predict antibody properties from embeddings"""
    
    def __init__(self):
        if not SKLEARN_AVAILABLE:
            raise ImportError("scikit-learn required for property prediction")
        
        self.models = {}
        self.scaler = StandardScaler()
        print("✅ PropertyPredictor initialized")
    
    def prepare_training_data(self, embeddings: np.ndarray, 
                             properties: np.ndarray) -> Tuple:
        """Prepare training data"""
        # Scale embeddings
        embeddings_scaled = self.scaler.fit_transform(embeddings)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            embeddings_scaled, properties, test_size=0.2, random_state=42
        )
        
        return X_train, X_test, y_train, y_test
    
    def train_affinity_predictor(self, embeddings: np.ndarray, 
                                affinities: np.ndarray) -> Dict:
        """Train predictor for antibody-antigen affinity"""
        print(f"Training affinity predictor with {len(embeddings)} samples...")
        
        # Prepare data
        X_train, X_test, y_train, y_test = self.prepare_training_data(
            embeddings, affinities
        )
        
        # Train model
        model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        
        model.fit(X_train, y_train)
        
        # Evaluate
        y_pred = model.predict(X_test)
        r2 = r2_score(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        
        print(f"  Model trained:")
        print(f"    R² score: {r2:.3f}")
        print(f"    RMSE: {rmse:.3f}")
        
        # Store model
        self.models['affinity'] = model
        
        return {
            'model_type': 'regression',
            'target': 'affinity',
            'r2_score': r2,
            'rmse': rmse,
            'n_samples': len(embeddings),
            'feature_importance': model.feature_importances_.tolist()
        }
    
    def train_stability_predictor(self, embeddings: np.ndarray,
                                 stabilities: np.ndarray) -> Dict:
        """Train predictor for antibody stability"""
        print(f"Training stability predictor with {len(embeddings)} samples...")
        
        # Prepare data
        X_train, X_test, y_train, y_test = self.prepare_training_data(
            embeddings, stabilities
        )
        
        # Train model
        model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        
        model.fit(X_train, y_train)
        
        # Evaluate
        y_pred = model.predict(X_test)
        r2 = r2_score(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        
        print(f"  Model trained:")
        print(f"    R² score: {r2:.3f}")
        print(f"    RMSE: {rmse:.3f}")
        
        # Store model
        self.models['stability'] = model
        
        return {
            'model_type': 'regression',
            'target': 'stability',
            'r2_score': r2,
            'rmse': rmse,
            'n_samples': len(embeddings),
            'feature_importance': model.feature_importances_.tolist()
        }
    
    def train_binding_classifier(self, embeddings: np.ndarray,
                                labels: np.ndarray) -> Dict:
        """Train classifier for binding/non-binding"""
        print(f"Training binding classifier with {len(embeddings)} samples...")
        
        # Prepare data
        X_train, X_test, y_train, y_test = self.prepare_training_data(
            embeddings, labels
        )
        
        # Train model
        model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        
        model.fit(X_train, y_train)
        
        # Evaluate
        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"  Model trained:")
        print(f"    Accuracy: {accuracy:.3f}")
        
        # Store model
        self.models['binding'] = model
        
        return {
            'model_type': 'classification',
            'target': 'binding',
            'accuracy': accuracy,
            'n_samples': len(embeddings),
            'feature_importance': model.feature_importances_.tolist()
        }
    
    def predict_affinity(self, embedding: np.ndarray) -> float:
        """Predict affinity for a single embedding"""
        if 'affinity' not in self.models:
            raise ValueError("Affinity predictor not trained")
        
        embedding_scaled = self.scaler.transform(embedding.reshape(1, -1))
        prediction = self.models['affinity'].predict(embedding_scaled)[0]
        
        return float(prediction)
    
    def predict_stability(self, embedding: np.ndarray) -> float:
        """Predict stability for a single embedding"""
        if 'stability' not in self.models:
            raise ValueError("Stability predictor not trained")
        
        embedding_scaled = self.scaler.transform(embedding.reshape(1, -1))
        prediction = self.models['stability'].predict(embedding_scaled)[0]
        
        return float(prediction)
    
    def predict_binding(self, embedding: np.ndarray) -> int:
        """Predict binding for a single embedding"""
        if 'binding' not in self.models:
            raise ValueError("Binding classifier not trained")
        
        embedding_scaled = self.scaler.transform(embedding.reshape(1, -1))
        prediction = self.models['binding'].predict(embedding_scaled)[0]
        
        return int(prediction)
    
    def predict_for_antibody(self, pdb_path: str, 
                            esm_model=None) -> Dict:
        """Predict properties for an antibody"""
        print(f"Predicting properties for: {Path(pdb_path).name}")
        
        # Get embedding if not provided
        if esm_model is None:
            from .esm_integration import ESMEmbedding
            esm_model = ESMEmbedding()
        
        # Get embedding
        embedding_results = esm_model.embed_antibody_from_pdb(pdb_path)
        embedding = np.array(embedding_results['combined_embedding'])
        
        predictions = {
            'antibody': Path(pdb_path).name,
            'chains': embedding_results['chains'],
            'embedding_dim': embedding.shape[0]
        }
        
        # Make predictions if models are trained
        try:
            if 'affinity' in self.models:
                affinity = self.predict_affinity(embedding)
                predictions['predicted_affinity'] = affinity
                print(f"  Predicted affinity: {affinity:.3f}")
        
        except ValueError:
            pass
        
        try:
            if 'stability' in self.models:
                stability = self.predict_stability(embedding)
                predictions['predicted_stability'] = stability
                print(f"  Predicted stability: {stability:.3f}")
        
        except ValueError:
            pass
        
        try:
            if 'binding' in self.models:
                binding = self.predict_binding(embedding)
                predictions['predicted_binding'] = bool(binding)
                print(f"  Predicted binding: {bool(binding)}")
        
        except ValueError:
            pass
        
        # Save predictions
        output_file = paths.ML_RESULTS / f"{Path(pdb_path).stem}_predictions.json"
        import json
        with open(output_file, 'w') as f:
            json.dump(predictions, f, indent=2)
        
        print(f"✅ Predictions saved: {output_file}")
        
        return predictions
    
    def create_synthetic_dataset(self, n_samples: int = 100) -> Tuple:
        """Create synthetic dataset for demonstration"""
        print(f"Creating synthetic dataset with {n_samples} samples...")
        
        # Generate random embeddings (simulating ESM embeddings)
        n_features = config.EMBEDDING_DIM
        embeddings = np.random.randn(n_samples, n_features)
        
        # Generate synthetic properties
        # Affinity: function of embedding features
        affinities = 0.5 + 0.1 * embeddings[:, 0] + 0.05 * embeddings[:, 1] + np.random.randn(n_samples) * 0.1
        
        # Stability: different function
        stabilities = 0.6 + 0.08 * embeddings[:, 2] + 0.03 * embeddings[:, 3] + np.random.randn(n_samples) * 0.08
        
        # Binding: binary classification
        binding_scores = 0.4 + 0.15 * embeddings[:, 4] + 0.1 * embeddings[:, 5]
        binding_labels = (binding_scores > 0.5).astype(int)
        
        # Save dataset
        dataset = {
            'embeddings': embeddings.tolist(),
            'affinities': affinities.tolist(),
            'stabilities': stabilities.tolist(),
            'binding_labels': binding_labels.tolist()
        }
        
        dataset_file = paths.ML_RESULTS / "synthetic_dataset.json"
        import json
        with open(dataset_file, 'w') as f:
            json.dump(dataset, f, indent=2)
        
        print(f"✅ Synthetic dataset saved: {dataset_file}")
        
        return embeddings, affinities, stabilities, binding_labels
    
    def train_all_models(self, synthetic: bool = True) -> Dict:
        """Train all property prediction models"""
        results = {}
        
        if synthetic:
            # Use synthetic data
            embeddings, affinities, stabilities, binding_labels = self.create_synthetic_dataset()
        else:
            # Load real data (would need to be implemented)
            raise NotImplementedError("Real data training not implemented")
        
        # Train models
        print("\n🔬 Training property prediction models...")
        
        # Affinity predictor
        affinity_results = self.train_affinity_predictor(embeddings, affinities)
        results['affinity'] = affinity_results
        
        # Stability predictor
        stability_results = self.train_stability_predictor(embeddings, stabilities)
        results['stability'] = stability_results
        
        # Binding classifier
        binding_results = self.train_binding_classifier(embeddings, binding_labels)
        results['binding'] = binding_results
        
        # Save model results
        results_file = paths.ML_RESULTS / "model_training_results.json"
        import json
        with open(results_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"✅ Model training results saved: {results_file}")
        
        return results
    
    def evaluate_on_designs(self, designs: List[str]) -> pd.DataFrame:
        """Evaluate trained models on designed antibodies"""
        from .esm_integration import ESMEmbedding
        
        print(f"\n📊 Evaluating models on {len(designs)} designs...")
        
        esm = ESMEmbedding()
        all_predictions = []
        
        for design in designs:
            try:
                predictions = self.predict_for_antibody(str(design), esm)
                all_predictions.append(predictions)
            except Exception as e:
                print(f"  ⚠️ Failed to predict for {design}: {e}")
        
        if all_predictions:
            df = pd.DataFrame(all_predictions)
            
            # Save predictions
            csv_path = paths.ML_RESULTS / "antibody_predictions.csv"
            df.to_csv(csv_path, index=False)
            
            print(f"✅ Predictions saved: {csv_path}")
            
            # Print summary
            if 'predicted_affinity' in df.columns:
                print(f"\n📈 Affinity Predictions:")
                print(f"  Average: {df['predicted_affinity'].mean():.3f}")
                print(f"  Best: {df['predicted_affinity'].max():.3f}")
            
            if 'predicted_stability' in df.columns:
                print(f"\n📈 Stability Predictions:")
                print(f"  Average: {df['predicted_stability'].mean():.3f}")
                print(f"  Best: {df['predicted_stability'].max():.3f}")
            
            return df
        
        return pd.DataFrame()

def main():
    """Main function for standalone execution"""
    if not SKLEARN_AVAILABLE:
        print("❌ scikit-learn required for property prediction")
        return 1
    
    try:
        # Initialize predictor
        predictor = PropertyPredictor()
        
        # Train models with synthetic data
        print("🧪 Training with synthetic data...")
        training_results = predictor.train_all_models(synthetic=True)
        
        # Test on designed antibodies
        designs = paths.list_designs()
        
        if designs:
            print(f"\n🔬 Testing on {len(designs)} designed antibodies...")
            df = predictor.evaluate_on_designs([str(d) for d in designs[:3]])
        
        return 0
        
    except Exception as e:
        print(f"❌ Property prediction failed: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())