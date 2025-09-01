import redis
import json
import os
import logging
import psycopg2
from datetime import datetime
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.preprocessing import StandardScaler
import joblib
import pickle
from typing import Dict, List, Any, Tuple
import warnings
warnings.filterwarnings('ignore')

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/guardian_droid")
MODEL_PATH = "/app/models/"

# Initialize connections
redis_client = redis.from_url(REDIS_URL)

class MLClassifier:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = []
        self.is_trained = False
        
        # Load existing model if available
        self._load_model()
    
    def _load_model(self):
        """Load existing trained model"""
        try:
            if os.path.exists(f"{MODEL_PATH}/model.pkl"):
                self.model = joblib.load(f"{MODEL_PATH}/model.pkl")
                self.scaler = joblib.load(f"{MODEL_PATH}/scaler.pkl")
                self.feature_names = joblib.load(f"{MODEL_PATH}/features.pkl")
                self.is_trained = True
                logger.info("Loaded existing ML model")
            else:
                logger.info("No existing model found, will train new model")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
    
    def _save_model(self):
        """Save trained model"""
        try:
            os.makedirs(MODEL_PATH, exist_ok=True)
            joblib.dump(self.model, f"{MODEL_PATH}/model.pkl")
            joblib.dump(self.scaler, f"{MODEL_PATH}/scaler.pkl")
            joblib.dump(self.feature_names, f"{MODEL_PATH}/features.pkl")
            logger.info("Model saved successfully")
        except Exception as e:
            logger.error(f"Failed to save model: {e}")
    
    def extract_features(self, static_results: Dict, dynamic_results: Dict) -> Dict[str, Any]:
        """Extract features from static and dynamic analysis results"""
        features = {}
        
        try:
            # Static analysis features
            if static_results:
                static_features = self._extract_static_features(static_results)
                features.update(static_features)
            
            # Dynamic analysis features
            if dynamic_results:
                dynamic_features = self._extract_dynamic_features(dynamic_results)
                features.update(dynamic_features)
            
            # Contextual features
            contextual_features = self._extract_contextual_features(static_results, dynamic_results)
            features.update(contextual_features)
            
            return features
            
        except Exception as e:
            logger.error(f"Feature extraction failed: {e}")
            return {}
    
    def _extract_static_features(self, static_results: Dict) -> Dict[str, Any]:
        """Extract features from static analysis"""
        features = {}
        
        try:
            # Permission-based features
            permissions = static_results.get("permissions", {})
            features["high_risk_permission_count"] = permissions.get("high_risk_count", 0)
            features["total_permissions"] = permissions.get("total_permissions", 0)
            features["permission_risk_score"] = permissions.get("permission_risk_score", 0)
            
            # Certificate features
            certificate = static_results.get("certificate", {})
            features["is_self_signed"] = 1 if certificate.get("is_self_signed", False) else 0
            features["certificate_risk_score"] = certificate.get("certificate_risk_score", 0)
            
            # Code analysis features
            code_analysis = static_results.get("code_analysis", {})
            features["total_methods"] = code_analysis.get("total_methods", 0)
            features["total_classes"] = code_analysis.get("total_classes", 0)
            features["native_methods"] = code_analysis.get("native_methods", 0)
            features["external_methods"] = code_analysis.get("external_methods", 0)
            features["code_complexity"] = code_analysis.get("code_complexity", 0)
            features["code_risk_score"] = code_analysis.get("code_risk_score", 0)
            
            # String analysis features
            string_analysis = static_results.get("string_analysis", {})
            features["total_strings"] = string_analysis.get("total_strings", 0)
            features["average_entropy"] = string_analysis.get("average_entropy", 0)
            features["suspicious_strings_count"] = len(string_analysis.get("suspicious_strings", []))
            features["string_risk_score"] = string_analysis.get("string_risk_score", 0)
            
            # API analysis features
            api_analysis = static_results.get("api_analysis", {})
            features["total_api_calls"] = api_analysis.get("total_api_calls", 0)
            features["suspicious_api_count"] = api_analysis.get("suspicious_api_count", 0)
            features["api_risk_score"] = api_analysis.get("api_risk_score", 0)
            
            # Obfuscation features
            obfuscation = static_results.get("obfuscation", {})
            features["is_obfuscated"] = 1 if obfuscation.get("is_obfuscated", False) else 0
            features["obfuscation_score"] = obfuscation.get("obfuscation_score", 0)
            
            # Banking indicators
            banking_indicators = static_results.get("banking_indicators", {})
            features["is_banking_targeted"] = 1 if banking_indicators.get("is_banking_targeted", False) else 0
            features["banking_risk_score"] = banking_indicators.get("banking_risk_score", 0)
            features["banking_indicators_count"] = len(banking_indicators.get("banking_indicators", []))
            
            # Overall static risk
            features["static_risk_score"] = static_results.get("risk_score", 0)
            
        except Exception as e:
            logger.error(f"Static feature extraction failed: {e}")
        
        return features
    
    def _extract_dynamic_features(self, dynamic_results: Dict) -> Dict[str, Any]:
        """Extract features from dynamic analysis"""
        features = {}
        
        try:
            # Behavior analysis features
            behavior_analysis = dynamic_results.get("behavior_analysis", {})
            features["total_behaviors"] = behavior_analysis.get("total_behaviors", 0)
            features["monitoring_duration"] = behavior_analysis.get("monitoring_duration", 0)
            
            # Count specific behaviors
            behaviors = behavior_analysis.get("monitored_behaviors", [])
            features["overlay_attack_count"] = len([b for b in behaviors if b.get("type") == "overlay_attack"])
            features["keylogger_count"] = len([b for b in behaviors if b.get("type") == "keylogger"])
            features["sms_interception_count"] = len([b for b in behaviors if b.get("type") == "sms_interception"])
            features["network_communication_count"] = len([b for b in behaviors if b.get("type") == "network_communication"])
            features["file_operations_count"] = len([b for b in behaviors if b.get("type") == "file_operations"])
            features["contact_access_count"] = len([b for b in behaviors if b.get("type") == "contact_access"])
            
            # Network analysis features
            network_analysis = dynamic_results.get("network_analysis", {})
            features["total_connections"] = network_analysis.get("total_connections", 0)
            features["suspicious_connections"] = network_analysis.get("suspicious_count", 0)
            
            # File analysis features
            file_analysis = dynamic_results.get("file_analysis", {})
            features["total_file_operations"] = file_analysis.get("total_operations", 0)
            features["suspicious_file_operations"] = file_analysis.get("suspicious_count", 0)
            
            # API monitoring features
            api_monitoring = dynamic_results.get("api_monitoring", {})
            features["monitored_apis"] = api_monitoring.get("monitored_apis", 0)
            features["suspicious_api_calls"] = api_monitoring.get("suspicious_api_count", 0)
            
            # Overlay detection features
            overlay_detection = dynamic_results.get("overlay_detection", {})
            features["total_overlay_windows"] = overlay_detection.get("total_overlay_windows", 0)
            features["banking_overlays"] = len(overlay_detection.get("banking_overlays", []))
            features["overlay_attack_detected"] = 1 if overlay_detection.get("overlay_attack_detected", False) else 0
            features["overlay_risk_score"] = overlay_detection.get("overlay_risk_score", 0)
            
            # Overall dynamic risk
            features["dynamic_risk_score"] = dynamic_results.get("risk_score", 0)
            
        except Exception as e:
            logger.error(f"Dynamic feature extraction failed: {e}")
        
        return features
    
    def _extract_contextual_features(self, static_results: Dict, dynamic_results: Dict) -> Dict[str, Any]:
        """Extract contextual features"""
        features = {}
        
        try:
            # Combined risk scores
            static_risk = static_results.get("risk_score", 0) if static_results else 0
            dynamic_risk = dynamic_results.get("risk_score", 0) if dynamic_results else 0
            
            features["combined_risk_score"] = (static_risk + dynamic_risk) / 2
            features["risk_score_difference"] = abs(static_risk - dynamic_risk)
            
            # Feature ratios
            if static_results:
                permissions = static_results.get("permissions", {})
                total_perms = permissions.get("total_permissions", 1)
                high_risk_perms = permissions.get("high_risk_count", 0)
                features["high_risk_permission_ratio"] = high_risk_perms / total_perms if total_perms > 0 else 0
            
            if dynamic_results:
                behavior_analysis = dynamic_results.get("behavior_analysis", {})
                total_behaviors = behavior_analysis.get("total_behaviors", 1)
                features["suspicious_behavior_ratio"] = total_behaviors / 60  # per minute
            
            # Consistency indicators
            features["static_dynamic_consistency"] = 1 if abs(static_risk - dynamic_risk) < 20 else 0
            
        except Exception as e:
            logger.error(f"Contextual feature extraction failed: {e}")
        
        return features
    
    def train_model(self, training_data: List[Dict]) -> bool:
        """Train the ML model with provided data"""
        try:
            if not training_data:
                logger.warning("No training data provided")
                return False
            
            # Extract features and labels
            X = []
            y = []
            
            for sample in training_data:
                features = self.extract_features(
                    sample.get("static_results", {}),
                    sample.get("dynamic_results", {})
                )
                
                if features:
                    X.append(list(features.values()))
                    y.append(1 if sample.get("is_malicious", False) else 0)
            
            if len(X) < 10:
                logger.warning("Insufficient training data")
                return False
            
            # Convert to numpy arrays
            X = np.array(X)
            y = np.array(y)
            
            # Store feature names
            self.feature_names = list(training_data[0].get("static_results", {}).keys())
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            
            # Scale features
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Train model (Random Forest)
            self.model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                n_jobs=-1
            )
            
            self.model.fit(X_train_scaled, y_train)
            
            # Evaluate model
            y_pred = self.model.predict(X_test_scaled)
            accuracy = self.model.score(X_test_scaled, y_test)
            
            logger.info(f"Model trained successfully. Accuracy: {accuracy:.3f}")
            logger.info(f"Classification Report:\n{classification_report(y_test, y_pred)}")
            
            # Save model
            self._save_model()
            self.is_trained = True
            
            return True
            
        except Exception as e:
            logger.error(f"Model training failed: {e}")
            return False
    
    def predict(self, static_results: Dict, dynamic_results: Dict) -> Dict[str, Any]:
        """Predict if APK is malicious"""
        try:
            if not self.is_trained or not self.model:
                logger.warning("Model not trained, using rule-based prediction")
                return self._rule_based_prediction(static_results, dynamic_results)
            
            # Extract features
            features = self.extract_features(static_results, dynamic_results)
            
            if not features:
                logger.warning("No features extracted, using rule-based prediction")
                return self._rule_based_prediction(static_results, dynamic_results)
            
            # Convert to array and scale
            X = np.array([list(features.values())])
            X_scaled = self.scaler.transform(X)
            
            # Make prediction
            prediction = self.model.predict(X_scaled)[0]
            probability = self.model.predict_proba(X_scaled)[0]
            
            # Get feature importance
            feature_importance = dict(zip(features.keys(), self.model.feature_importances_))
            
            return {
                "prediction": "malicious" if prediction == 1 else "benign",
                "confidence": float(max(probability)),
                "malicious_probability": float(probability[1]),
                "benign_probability": float(probability[0]),
                "feature_importance": feature_importance,
                "features_used": features,
                "model_used": "ml_model"
            }
            
        except Exception as e:
            logger.error(f"ML prediction failed: {e}")
            return self._rule_based_prediction(static_results, dynamic_results)
    
    def _rule_based_prediction(self, static_results: Dict, dynamic_results: Dict) -> Dict[str, Any]:
        """Rule-based prediction as fallback"""
        try:
            risk_score = 0
            risk_factors = []
            
            # Static analysis rules
            if static_results:
                static_risk = static_results.get("risk_score", 0)
                risk_score += static_risk * 0.6
                
                if static_risk > 50:
                    risk_factors.append("High static analysis risk score")
                
                # Check for specific indicators
                permissions = static_results.get("permissions", {})
                if permissions.get("high_risk_count", 0) > 3:
                    risk_factors.append("Multiple high-risk permissions")
                    risk_score += 20
                
                banking_indicators = static_results.get("banking_indicators", {})
                if banking_indicators.get("is_banking_targeted", False):
                    risk_factors.append("Targets banking applications")
                    risk_score += 25
            
            # Dynamic analysis rules
            if dynamic_results:
                dynamic_risk = dynamic_results.get("risk_score", 0)
                risk_score += dynamic_risk * 0.4
                
                if dynamic_risk > 50:
                    risk_factors.append("High dynamic analysis risk score")
                
                # Check for specific behaviors
                overlay_detection = dynamic_results.get("overlay_detection", {})
                if overlay_detection.get("overlay_attack_detected", False):
                    risk_factors.append("Overlay attack detected")
                    risk_score += 30
                
                behavior_analysis = dynamic_results.get("behavior_analysis", {})
                behaviors = behavior_analysis.get("monitored_behaviors", [])
                if len(behaviors) > 2:
                    risk_factors.append("Multiple suspicious behaviors")
                    risk_score += 15
            
            # Determine prediction
            is_malicious = risk_score > 60
            confidence = min(risk_score / 100, 0.95)
            
            return {
                "prediction": "malicious" if is_malicious else "benign",
                "confidence": confidence,
                "malicious_probability": risk_score / 100,
                "benign_probability": 1 - (risk_score / 100),
                "risk_score": risk_score,
                "risk_factors": risk_factors,
                "model_used": "rule_based"
            }
            
        except Exception as e:
            logger.error(f"Rule-based prediction failed: {e}")
            return {
                "prediction": "unknown",
                "confidence": 0.0,
                "malicious_probability": 0.5,
                "benign_probability": 0.5,
                "risk_score": 50,
                "risk_factors": ["Analysis failed"],
                "model_used": "fallback"
            }

def process_ml_queue():
    """Process ML inference queue"""
    logger.info("Starting ML inference service...")
    
    while True:
        try:
            # Get analysis ID from queue
            analysis_id = redis_client.brpop("ml_inference_queue", timeout=1)
            
            if analysis_id:
                analysis_id = analysis_id[1].decode('utf-8')
                logger.info(f"Processing ML inference for {analysis_id}")
                
                # Get analysis results from database
                static_results, dynamic_results = get_analysis_results(analysis_id)
                
                if static_results or dynamic_results:
                    # Perform ML prediction
                    classifier = MLClassifier()
                    prediction = classifier.predict(static_results, dynamic_results)
                    
                    # Save results to database
                    save_ml_results(analysis_id, prediction)
                    
                    # Update analysis status
                    update_analysis_status(analysis_id, prediction)
                    
                    logger.info(f"ML inference completed for {analysis_id}: {prediction['prediction']}")
                
        except Exception as e:
            logger.error(f"Error in ML inference service: {e}")
            continue

def get_analysis_results(analysis_id: str) -> Tuple[Dict, Dict]:
    """Get static and dynamic analysis results from database"""
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        
        # Get static analysis results
        cursor.execute("""
            SELECT * FROM static_analysis WHERE analysis_id = %s
        """, (analysis_id,))
        static_row = cursor.fetchone()
        
        # Get dynamic analysis results
        cursor.execute("""
            SELECT * FROM dynamic_analysis WHERE analysis_id = %s
        """, (analysis_id,))
        dynamic_row = cursor.fetchone()
        
        static_results = {}
        dynamic_results = {}
        
        if static_row:
            static_results = {
                "basic_info": json.loads(static_row[2]) if static_row[2] else {},
                "permissions": json.loads(static_row[3]) if static_row[3] else {},
                "certificate": json.loads(static_row[4]) if static_row[4] else {},
                "manifest": json.loads(static_row[5]) if static_row[5] else {},
                "code_analysis": json.loads(static_row[6]) if static_row[6] else {},
                "string_analysis": json.loads(static_row[7]) if static_row[7] else {},
                "api_analysis": json.loads(static_row[8]) if static_row[8] else {},
                "obfuscation": json.loads(static_row[9]) if static_row[9] else {},
                "banking_indicators": json.loads(static_row[10]) if static_row[10] else {},
                "risk_score": static_row[11] or 0,
                "risk_factors": json.loads(static_row[12]) if static_row[12] else []
            }
        
        if dynamic_row:
            dynamic_results = {
                "behavior_analysis": json.loads(dynamic_row[2]) if dynamic_row[2] else {},
                "network_analysis": json.loads(dynamic_row[3]) if dynamic_row[3] else {},
                "file_analysis": json.loads(dynamic_row[4]) if dynamic_row[4] else {},
                "api_monitoring": json.loads(dynamic_row[5]) if dynamic_row[5] else {},
                "overlay_detection": json.loads(dynamic_row[6]) if dynamic_row[6] else {},
                "risk_score": dynamic_row[7] or 0,
                "risk_factors": json.loads(dynamic_row[8]) if dynamic_row[8] else []
            }
        
        cursor.close()
        conn.close()
        
        return static_results, dynamic_results
        
    except Exception as e:
        logger.error(f"Failed to get analysis results for {analysis_id}: {e}")
        return {}, {}

def save_ml_results(analysis_id: str, prediction: Dict[str, Any]):
    """Save ML results to database"""
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO ml_results (
                analysis_id, prediction, confidence, malicious_probability,
                benign_probability, risk_score, risk_factors, model_used,
                feature_importance, created_at
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (analysis_id) DO UPDATE SET
                prediction = EXCLUDED.prediction,
                confidence = EXCLUDED.confidence,
                malicious_probability = EXCLUDED.malicious_probability,
                benign_probability = EXCLUDED.benign_probability,
                risk_score = EXCLUDED.risk_score,
                risk_factors = EXCLUDED.risk_factors,
                model_used = EXCLUDED.model_used,
                feature_importance = EXCLUDED.feature_importance,
                updated_at = NOW()
        """, (
            analysis_id,
            prediction.get("prediction", "unknown"),
            prediction.get("confidence", 0.0),
            prediction.get("malicious_probability", 0.0),
            prediction.get("benign_probability", 0.0),
            prediction.get("risk_score", 0),
            json.dumps(prediction.get("risk_factors", [])),
            prediction.get("model_used", "unknown"),
            json.dumps(prediction.get("feature_importance", {})),
            datetime.utcnow()
        ))
        
        conn.commit()
        cursor.close()
        conn.close()
        
    except Exception as e:
        logger.error(f"Failed to save ML results for {analysis_id}: {e}")

def update_analysis_status(analysis_id: str, prediction: Dict[str, Any]):
    """Update analysis status based on ML prediction"""
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        
        status = "malicious" if prediction.get("prediction") == "malicious" else "benign"
        
        cursor.execute("""
            UPDATE analyses 
            SET status = %s, updated_at = NOW()
            WHERE id = %s
        """, (status, analysis_id))
        
        conn.commit()
        cursor.close()
        conn.close()
        
    except Exception as e:
        logger.error(f"Failed to update analysis status for {analysis_id}: {e}")

if __name__ == "__main__":
    process_ml_queue()
