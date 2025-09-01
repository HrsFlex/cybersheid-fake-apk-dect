import redis
import json
import os
import tempfile
import logging
import psycopg2
from datetime import datetime
import minio
from minio.error import S3Error
import androguard.core.bytecodes.apk as apk
import androguard.core.bytecodes.dvm as dvm
import androguard.core.analysis.analysis as analysis
import androguard.decompiler.decompiler as decompiler
import hashlib
import re
from typing import Dict, List, Any, Tuple
import math

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/guardian_droid")
MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "localhost:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "minioadmin")

# Initialize connections
redis_client = redis.from_url(REDIS_URL)
minio_client = minio.Minio(
    MINIO_ENDPOINT,
    access_key=MINIO_ACCESS_KEY,
    secret_key=MINIO_SECRET_KEY,
    secure=False
)

# Banking-specific high-risk permissions
HIGH_RISK_PERMISSIONS = [
    "android.permission.SYSTEM_ALERT_WINDOW",  # Overlay attacks
    "android.permission.BIND_ACCESSIBILITY_SERVICE",  # Keylogging
    "android.permission.RECEIVE_SMS",  # OTP interception
    "android.permission.CALL_PHONE",  # Unauthorized calls
    "android.permission.READ_CONTACTS",  # Contact harvesting
    "android.permission.WRITE_EXTERNAL_STORAGE",  # Data exfiltration
    "android.permission.READ_EXTERNAL_STORAGE",  # Data harvesting
    "android.permission.INTERNET",  # C&C communication
    "android.permission.ACCESS_NETWORK_STATE",  # Network monitoring
    "android.permission.ACCESS_WIFI_STATE",  # Network reconnaissance
    "android.permission.READ_PHONE_STATE",  # Device fingerprinting
    "android.permission.GET_ACCOUNTS",  # Account harvesting
    "android.permission.READ_CALL_LOG",  # Call log harvesting
    "android.permission.SEND_SMS",  # SMS abuse
    "android.permission.WRITE_SMS",  # SMS manipulation
]

# Suspicious API calls and patterns
SUSPICIOUS_APIS = [
    "android.app.ActivityManager.getRunningTasks",
    "android.content.pm.PackageManager.getInstalledPackages",
    "android.telephony.TelephonyManager.getDeviceId",
    "android.telephony.TelephonyManager.getSubscriberId",
    "android.telephony.SmsManager.sendTextMessage",
    "android.webkit.WebView.loadUrl",
    "android.webkit.WebView.addJavascriptInterface",
    "android.view.WindowManager.addView",
    "android.accessibilityservice.AccessibilityService",
    "android.content.ContentResolver.query",
    "java.net.URL.openConnection",
    "javax.crypto.Cipher.doFinal",
    "android.util.Base64.encode",
    "android.util.Base64.decode",
]

# Banking app package patterns
BANKING_PACKAGES = [
    "com.chase.sig.android",
    "com.wellsfargo.mobile",
    "com.bankofamerica.mobile",
    "com.citibank.mobile",
    "com.usaa.mobile.android",
    "com.pnc.ecommerce.mobile",
    "com.capitalone.mobile",
    "com.td",
    "com.rbc.mobile.android",
    "com.scotiabank.mobile",
]

class StaticAnalyzer:
    def __init__(self):
        self.apk_file = None
        self.apk_analysis = None
        self.dvm_analysis = None
        self.analysis = None
        
    def analyze_apk(self, apk_path: str) -> Dict[str, Any]:
        """Perform comprehensive static analysis on APK"""
        try:
            # Load APK
            self.apk_file = apk.APK(apk_path)
            self.dvm_analysis = dvm.DalvikVMFormat(self.apk_file.get_dex())
            self.analysis = analysis.Analysis(self.dvm_analysis)
            
            results = {
                "basic_info": self._analyze_basic_info(),
                "permissions": self._analyze_permissions(),
                "certificate": self._analyze_certificate(),
                "manifest": self._analyze_manifest(),
                "code_analysis": self._analyze_code(),
                "string_analysis": self._analyze_strings(),
                "api_analysis": self._analyze_api_calls(),
                "obfuscation": self._analyze_obfuscation(),
                "banking_indicators": self._analyze_banking_indicators(),
                "risk_score": 0,
                "risk_factors": []
            }
            
            # Calculate overall risk score
            results["risk_score"], results["risk_factors"] = self._calculate_risk_score(results)
            
            return results
            
        except Exception as e:
            logger.error(f"Static analysis failed: {e}")
            return {"error": str(e)}
    
    def _analyze_basic_info(self) -> Dict[str, Any]:
        """Analyze basic APK information"""
        return {
            "package_name": self.apk_file.get_package(),
            "version_name": self.apk_file.get_androidversion_name(),
            "version_code": self.apk_file.get_androidversion_code(),
            "min_sdk": self.apk_file.get_min_sdk_version(),
            "target_sdk": self.apk_file.get_target_sdk_version(),
            "file_size": os.path.getsize(self.apk_file.get_filename()),
            "md5": self._calculate_md5(),
            "sha256": self._calculate_sha256(),
        }
    
    def _analyze_permissions(self) -> Dict[str, Any]:
        """Analyze APK permissions"""
        permissions = self.apk_file.get_permissions()
        high_risk_permissions = [p for p in permissions if p in HIGH_RISK_PERMISSIONS]
        
        return {
            "total_permissions": len(permissions),
            "high_risk_permissions": high_risk_permissions,
            "high_risk_count": len(high_risk_permissions),
            "all_permissions": permissions,
            "permission_risk_score": len(high_risk_permissions) * 10
        }
    
    def _analyze_certificate(self) -> Dict[str, Any]:
        """Analyze APK certificate"""
        try:
            cert = self.apk_file.get_certificate()
            if cert:
                return {
                    "issuer": dict(cert['issuer']),
                    "subject": dict(cert['subject']),
                    "serial_number": cert['serialNumber'],
                    "valid_from": cert['notBefore'],
                    "valid_until": cert['notAfter'],
                    "signature_algorithm": cert['signatureAlgorithm'],
                    "is_self_signed": self._is_self_signed(cert),
                    "certificate_risk_score": 0 if not self._is_self_signed(cert) else 20
                }
        except:
            pass
        
        return {"error": "Certificate analysis failed"}
    
    def _analyze_manifest(self) -> Dict[str, Any]:
        """Analyze Android manifest"""
        manifest = self.apk_file.get_android_manifest_xml()
        
        activities = self.apk_file.get_activities()
        services = self.apk_file.get_services()
        receivers = self.apk_file.get_receivers()
        
        return {
            "activities": activities,
            "services": services,
            "receivers": receivers,
            "activity_count": len(activities),
            "service_count": len(services),
            "receiver_count": len(receivers),
            "manifest_risk_score": self._calculate_manifest_risk(activities, services, receivers)
        }
    
    def _analyze_code(self) -> Dict[str, Any]:
        """Analyze code structure and patterns"""
        methods = self.dvm_analysis.get_methods()
        classes = self.dvm_analysis.get_classes()
        
        # Count different types of methods
        native_methods = [m for m in methods if m.get_access_flags_string() & 0x100]
        external_methods = [m for m in methods if m.get_access_flags_string() & 0x40000]
        
        return {
            "total_methods": len(methods),
            "total_classes": len(classes),
            "native_methods": len(native_methods),
            "external_methods": len(external_methods),
            "code_complexity": self._calculate_code_complexity(methods),
            "code_risk_score": len(native_methods) * 5 + len(external_methods) * 2
        }
    
    def _analyze_strings(self) -> Dict[str, Any]:
        """Analyze strings in the APK"""
        strings = self.dvm_analysis.get_strings()
        
        # Calculate string entropy
        entropy_scores = []
        suspicious_strings = []
        
        for string in strings:
            if len(string) > 10:  # Only analyze longer strings
                entropy = self._calculate_entropy(string)
                entropy_scores.append(entropy)
                
                # Check for suspicious patterns
                if self._is_suspicious_string(string):
                    suspicious_strings.append(string)
        
        avg_entropy = sum(entropy_scores) / len(entropy_scores) if entropy_scores else 0
        
        return {
            "total_strings": len(strings),
            "average_entropy": avg_entropy,
            "suspicious_strings": suspicious_strings,
            "high_entropy_strings": [s for s in strings if self._calculate_entropy(s) > 4.0],
            "string_risk_score": len(suspicious_strings) * 3 + (avg_entropy * 5)
        }
    
    def _analyze_api_calls(self) -> Dict[str, Any]:
        """Analyze API calls in the code"""
        suspicious_calls = []
        api_call_count = 0
        
        for method in self.dvm_analysis.get_methods():
            method_analysis = self.analysis.get_method(method)
            if method_analysis:
                for instruction in method_analysis.get_instructions():
                    for api in SUSPICIOUS_APIS:
                        if api in str(instruction):
                            suspicious_calls.append({
                                "method": str(method),
                                "api": api,
                                "instruction": str(instruction)
                            })
                    api_call_count += 1
        
        return {
            "total_api_calls": api_call_count,
            "suspicious_api_calls": suspicious_calls,
            "suspicious_api_count": len(suspicious_calls),
            "api_risk_score": len(suspicious_calls) * 8
        }
    
    def _analyze_obfuscation(self) -> Dict[str, Any]:
        """Analyze code obfuscation techniques"""
        obfuscation_indicators = []
        
        # Check for common obfuscation patterns
        methods = self.dvm_analysis.get_methods()
        classes = self.dvm_analysis.get_classes()
        
        # Short method names (common in obfuscation)
        short_methods = [m for m in methods if len(m.get_name()) < 3]
        if len(short_methods) > len(methods) * 0.1:
            obfuscation_indicators.append("High percentage of short method names")
        
        # Short class names
        short_classes = [c for c in classes if len(c.get_name().split('.')[-1]) < 3]
        if len(short_classes) > len(classes) * 0.1:
            obfuscation_indicators.append("High percentage of short class names")
        
        # Check for reflection usage
        reflection_usage = self._check_reflection_usage()
        if reflection_usage:
            obfuscation_indicators.append("Reflection usage detected")
        
        return {
            "obfuscation_indicators": obfuscation_indicators,
            "obfuscation_score": len(obfuscation_indicators) * 15,
            "is_obfuscated": len(obfuscation_indicators) > 0
        }
    
    def _analyze_banking_indicators(self) -> Dict[str, Any]:
        """Analyze banking-specific indicators"""
        indicators = []
        score = 0
        
        # Check if app targets banking apps
        package_name = self.apk_file.get_package().lower()
        for banking_pkg in BANKING_PACKAGES:
            if banking_pkg in package_name:
                indicators.append(f"Targets banking app: {banking_pkg}")
                score += 25
        
        # Check for overlay-related code
        if "SYSTEM_ALERT_WINDOW" in self.apk_file.get_permissions():
            indicators.append("Requests overlay permission")
            score += 20
        
        # Check for accessibility service
        if "BIND_ACCESSIBILITY_SERVICE" in self.apk_file.get_permissions():
            indicators.append("Requests accessibility service")
            score += 30
        
        # Check for SMS interception
        if "RECEIVE_SMS" in self.apk_file.get_permissions():
            indicators.append("Requests SMS reception permission")
            score += 15
        
        # Check for WebView usage (common in phishing)
        webview_usage = self._check_webview_usage()
        if webview_usage:
            indicators.append("WebView usage detected")
            score += 10
        
        return {
            "banking_indicators": indicators,
            "banking_risk_score": score,
            "is_banking_targeted": score > 0
        }
    
    def _calculate_risk_score(self, results: Dict[str, Any]) -> Tuple[int, List[str]]:
        """Calculate overall risk score"""
        risk_factors = []
        total_score = 0
        
        # Permission risk
        if results["permissions"]["permission_risk_score"] > 20:
            risk_factors.append("High-risk permissions detected")
            total_score += results["permissions"]["permission_risk_score"]
        
        # Certificate risk
        if "certificate_risk_score" in results["certificate"]:
            total_score += results["certificate"]["certificate_risk_score"]
            if results["certificate"]["certificate_risk_score"] > 0:
                risk_factors.append("Self-signed certificate")
        
        # Code risk
        if results["code_analysis"]["code_risk_score"] > 10:
            risk_factors.append("Suspicious code patterns")
            total_score += results["code_analysis"]["code_risk_score"]
        
        # String risk
        if results["string_analysis"]["string_risk_score"] > 15:
            risk_factors.append("Suspicious string patterns")
            total_score += results["string_analysis"]["string_risk_score"]
        
        # API risk
        if results["api_analysis"]["api_risk_score"] > 20:
            risk_factors.append("Suspicious API calls")
            total_score += results["api_analysis"]["api_risk_score"]
        
        # Obfuscation risk
        if results["obfuscation"]["obfuscation_score"] > 0:
            risk_factors.append("Code obfuscation detected")
            total_score += results["obfuscation"]["obfuscation_score"]
        
        # Banking risk
        if results["banking_indicators"]["banking_risk_score"] > 0:
            risk_factors.append("Banking-specific indicators")
            total_score += results["banking_indicators"]["banking_risk_score"]
        
        return min(total_score, 100), risk_factors
    
    def _calculate_md5(self) -> str:
        """Calculate MD5 hash of APK"""
        with open(self.apk_file.get_filename(), 'rb') as f:
            return hashlib.md5(f.read()).hexdigest()
    
    def _calculate_sha256(self) -> str:
        """Calculate SHA256 hash of APK"""
        with open(self.apk_file.get_filename(), 'rb') as f:
            return hashlib.sha256(f.read()).hexdigest()
    
    def _is_self_signed(self, cert) -> bool:
        """Check if certificate is self-signed"""
        return dict(cert['issuer']) == dict(cert['subject'])
    
    def _calculate_manifest_risk(self, activities, services, receivers) -> int:
        """Calculate manifest risk score"""
        risk = 0
        
        # Check for suspicious activities
        suspicious_activities = ["MainActivity", "LoginActivity", "WebViewActivity"]
        for activity in activities:
            if any(susp in activity for susp in suspicious_activities):
                risk += 5
        
        # Check for accessibility services
        if any("accessibility" in service.lower() for service in services):
            risk += 20
        
        return risk
    
    def _calculate_code_complexity(self, methods) -> float:
        """Calculate code complexity"""
        total_instructions = sum(len(m.get_instructions()) for m in methods)
        return total_instructions / len(methods) if methods else 0
    
    def _calculate_entropy(self, string: str) -> float:
        """Calculate Shannon entropy of a string"""
        if not string:
            return 0
        
        prob = [float(string.count(c)) / len(string) for c in set(string)]
        entropy = -sum(p * math.log2(p) for p in prob)
        return entropy
    
    def _is_suspicious_string(self, string: str) -> bool:
        """Check if string contains suspicious patterns"""
        suspicious_patterns = [
            r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+',
            r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
            r'password|passwd|pwd',
            r'credit.?card|cc.?num|card.?number',
            r'cvv|cvc|cvv2',
            r'expiry|expiration',
            r'bank.?account|account.?number',
            r'routing.?number|swift.?code|iban',
        ]
        
        for pattern in suspicious_patterns:
            if re.search(pattern, string, re.IGNORECASE):
                return True
        
        return False
    
    def _check_reflection_usage(self) -> bool:
        """Check for reflection usage in code"""
        reflection_apis = [
            "java.lang.reflect.Method.invoke",
            "java.lang.Class.forName",
            "java.lang.Class.getMethod",
        ]
        
        for method in self.dvm_analysis.get_methods():
            method_analysis = self.analysis.get_method(method)
            if method_analysis:
                for instruction in method_analysis.get_instructions():
                    for api in reflection_apis:
                        if api in str(instruction):
                            return True
        
        return False
    
    def _check_webview_usage(self) -> bool:
        """Check for WebView usage"""
        webview_apis = [
            "android.webkit.WebView",
            "WebView.loadUrl",
            "WebView.addJavascriptInterface",
        ]
        
        for method in self.dvm_analysis.get_methods():
            method_analysis = self.analysis.get_method(method)
            if method_analysis:
                for instruction in method_analysis.get_instructions():
                    for api in webview_apis:
                        if api in str(instruction):
                            return True
        
        return False

def process_analysis_queue():
    """Process static analysis queue"""
    logger.info("Starting static analysis worker...")
    
    while True:
        try:
            # Get analysis ID from queue
            analysis_id = redis_client.brpop("static_analysis_queue", timeout=1)
            
            if analysis_id:
                analysis_id = analysis_id[1].decode('utf-8')
                logger.info(f"Processing static analysis for {analysis_id}")
                
                # Download APK from MinIO
                apk_path = download_apk(analysis_id)
                if apk_path:
                    # Perform static analysis
                    analyzer = StaticAnalyzer()
                    results = analyzer.analyze_apk(apk_path)
                    
                    # Save results to database
                    save_static_results(analysis_id, results)
                    
                    # Clean up
                    os.remove(apk_path)
                    
                    logger.info(f"Static analysis completed for {analysis_id}")
                
        except Exception as e:
            logger.error(f"Error in static analysis worker: {e}")
            continue

def download_apk(analysis_id: str) -> str:
    """Download APK from MinIO"""
    try:
        # List objects in the analysis directory
        objects = minio_client.list_objects("apk-uploads", prefix=f"{analysis_id}/")
        
        for obj in objects:
            if obj.object_name.endswith('.apk'):
                # Download to temporary file
                temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.apk')
                minio_client.fget_object("apk-uploads", obj.object_name, temp_file.name)
                return temp_file.name
        
        return None
        
    except Exception as e:
        logger.error(f"Failed to download APK for {analysis_id}: {e}")
        return None

def save_static_results(analysis_id: str, results: Dict[str, Any]):
    """Save static analysis results to database"""
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO static_analysis (
                analysis_id, basic_info, permissions, certificate, manifest,
                code_analysis, string_analysis, api_analysis, obfuscation,
                banking_indicators, risk_score, risk_factors, created_at
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (analysis_id) DO UPDATE SET
                basic_info = EXCLUDED.basic_info,
                permissions = EXCLUDED.permissions,
                certificate = EXCLUDED.certificate,
                manifest = EXCLUDED.manifest,
                code_analysis = EXCLUDED.code_analysis,
                string_analysis = EXCLUDED.string_analysis,
                api_analysis = EXCLUDED.api_analysis,
                obfuscation = EXCLUDED.obfuscation,
                banking_indicators = EXCLUDED.banking_indicators,
                risk_score = EXCLUDED.risk_score,
                risk_factors = EXCLUDED.risk_factors,
                updated_at = NOW()
        """, (
            analysis_id,
            json.dumps(results.get("basic_info", {})),
            json.dumps(results.get("permissions", {})),
            json.dumps(results.get("certificate", {})),
            json.dumps(results.get("manifest", {})),
            json.dumps(results.get("code_analysis", {})),
            json.dumps(results.get("string_analysis", {})),
            json.dumps(results.get("api_analysis", {})),
            json.dumps(results.get("obfuscation", {})),
            json.dumps(results.get("banking_indicators", {})),
            results.get("risk_score", 0),
            json.dumps(results.get("risk_factors", [])),
            datetime.utcnow()
        ))
        
        # Update analysis status
        cursor.execute("""
            UPDATE analyses 
            SET status = 'static_completed', updated_at = NOW()
            WHERE id = %s
        """, (analysis_id,))
        
        conn.commit()
        cursor.close()
        conn.close()
        
    except Exception as e:
        logger.error(f"Failed to save static results for {analysis_id}: {e}")

if __name__ == "__main__":
    process_analysis_queue()
