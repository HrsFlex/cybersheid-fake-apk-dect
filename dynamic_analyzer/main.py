import redis
import json
import os
import tempfile
import logging
import psycopg2
from datetime import datetime
import minio
from minio.error import S3Error
import subprocess
import time
import threading
import docker
from typing import Dict, List, Any, Tuple
import re
import requests
import sqlite3
import shutil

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
docker_client = docker.from_env()

# Suspicious behaviors to monitor
SUSPICIOUS_BEHAVIORS = {
    "overlay_attack": {
        "indicators": ["SYSTEM_ALERT_WINDOW", "addView", "WindowManager"],
        "risk_score": 30
    },
    "keylogger": {
        "indicators": ["AccessibilityService", "onAccessibilityEvent", "getText"],
        "risk_score": 25
    },
    "sms_interception": {
        "indicators": ["RECEIVE_SMS", "onReceive", "SmsMessage"],
        "risk_score": 20
    },
    "network_communication": {
        "indicators": ["HttpURLConnection", "Socket", "URL.openConnection"],
        "risk_score": 15
    },
    "file_operations": {
        "indicators": ["FileOutputStream", "FileInputStream", "write"],
        "risk_score": 10
    },
    "contact_access": {
        "indicators": ["ContactsContract", "query", "READ_CONTACTS"],
        "risk_score": 15
    }
}

class DynamicAnalyzer:
    def __init__(self):
        self.container = None
        self.apk_path = None
        self.package_name = None
        self.analysis_results = {
            "behavior_analysis": {},
            "network_analysis": {},
            "file_analysis": {},
            "api_monitoring": {},
            "overlay_detection": {},
            "risk_score": 0,
            "risk_factors": []
        }
    
    def analyze_apk(self, apk_path: str, package_name: str) -> Dict[str, Any]:
        """Perform dynamic analysis on APK in sandboxed environment"""
        try:
            self.apk_path = apk_path
            self.package_name = package_name
            
            # Create Android emulator container
            self._setup_emulator()
            
            # Install APK
            self._install_apk()
            
            # Monitor behaviors
            self._monitor_behaviors()
            
            # Analyze network traffic
            self._analyze_network_traffic()
            
            # Analyze file operations
            self._analyze_file_operations()
            
            # Monitor API calls
            self._monitor_api_calls()
            
            # Detect overlay attacks
            self._detect_overlay_attacks()
            
            # Calculate risk score
            self._calculate_risk_score()
            
            return self.analysis_results
            
        except Exception as e:
            logger.error(f"Dynamic analysis failed: {e}")
            return {"error": str(e)}
        finally:
            self._cleanup()
    
    def _setup_emulator(self):
        """Setup Android emulator container"""
        try:
            # Create a custom Android emulator container
            self.container = docker_client.containers.run(
                "budtmo/docker-android-x86-11.0",
                detach=True,
                environment={
                    "DISPLAY": ":99",
                    "ANDROID_HOME": "/opt/android-sdk",
                    "PATH": "/opt/android-sdk/tools:/opt/android-sdk/platform-tools:$PATH"
                },
                volumes={
                    '/tmp/.X11-unix': {'bind': '/tmp/.X11-unix', 'mode': 'rw'},
                    '/dev/bus/usb': {'bind': '/dev/bus/usb', 'mode': 'rw'}
                },
                privileged=True,
                ports={'5555/tcp': 5555}
            )
            
            # Wait for emulator to start
            time.sleep(30)
            
            # Install monitoring tools
            self._install_monitoring_tools()
            
        except Exception as e:
            logger.error(f"Failed to setup emulator: {e}")
            raise
    
    def _install_monitoring_tools(self):
        """Install monitoring tools in the emulator"""
        try:
            # Install Frida for API monitoring
            self.container.exec_run("apt-get update")
            self.container.exec_run("apt-get install -y python3-pip")
            self.container.exec_run("pip3 install frida-tools")
            
            # Install network monitoring tools
            self.container.exec_run("apt-get install -y tcpdump")
            self.container.exec_run("apt-get install -y strace")
            
        except Exception as e:
            logger.error(f"Failed to install monitoring tools: {e}")
    
    def _install_apk(self):
        """Install APK in the emulator"""
        try:
            # Copy APK to container
            with open(self.apk_path, 'rb') as f:
                self.container.put_archive('/tmp/', f.read())
            
            # Install APK
            result = self.container.exec_run(f"adb install /tmp/{os.path.basename(self.apk_path)}")
            
            if result.exit_code != 0:
                raise Exception(f"Failed to install APK: {result.output.decode()}")
            
            logger.info(f"APK installed successfully: {self.package_name}")
            
        except Exception as e:
            logger.error(f"Failed to install APK: {e}")
            raise
    
    def _monitor_behaviors(self):
        """Monitor app behaviors during execution"""
        try:
            # Start app
            self.container.exec_run(f"adb shell am start -n {self.package_name}/.MainActivity")
            
            # Monitor for 60 seconds
            start_time = time.time()
            behaviors = []
            
            while time.time() - start_time < 60:
                # Check for suspicious behaviors
                for behavior_type, config in SUSPICIOUS_BEHAVIORS.items():
                    if self._detect_behavior(behavior_type, config):
                        behaviors.append({
                            "type": behavior_type,
                            "timestamp": datetime.utcnow().isoformat(),
                            "risk_score": config["risk_score"]
                        })
                
                time.sleep(5)
            
            self.analysis_results["behavior_analysis"] = {
                "monitored_behaviors": behaviors,
                "total_behaviors": len(behaviors),
                "monitoring_duration": 60
            }
            
        except Exception as e:
            logger.error(f"Behavior monitoring failed: {e}")
    
    def _detect_behavior(self, behavior_type: str, config: Dict) -> bool:
        """Detect specific behavior type"""
        try:
            if behavior_type == "overlay_attack":
                return self._detect_overlay_behavior()
            elif behavior_type == "keylogger":
                return self._detect_keylogger_behavior()
            elif behavior_type == "sms_interception":
                return self._detect_sms_behavior()
            elif behavior_type == "network_communication":
                return self._detect_network_behavior()
            elif behavior_type == "file_operations":
                return self._detect_file_behavior()
            elif behavior_type == "contact_access":
                return self._detect_contact_behavior()
            
            return False
            
        except Exception as e:
            logger.error(f"Behavior detection failed for {behavior_type}: {e}")
            return False
    
    def _detect_overlay_behavior(self) -> bool:
        """Detect overlay attack behavior"""
        try:
            # Check for SYSTEM_ALERT_WINDOW permission usage
            result = self.container.exec_run(
                f"adb shell dumpsys window windows | grep {self.package_name}"
            )
            
            # Check for overlay windows
            if "SYSTEM_ALERT_WINDOW" in result.output.decode():
                return True
            
            # Check for WindowManager usage
            result = self.container.exec_run(
                f"adb shell dumpsys activity {self.package_name} | grep WindowManager"
            )
            
            return "WindowManager" in result.output.decode()
            
        except Exception as e:
            logger.error(f"Overlay detection failed: {e}")
            return False
    
    def _detect_keylogger_behavior(self) -> bool:
        """Detect keylogger behavior"""
        try:
            # Check for accessibility service
            result = self.container.exec_run(
                "adb shell dumpsys accessibility | grep AccessibilityService"
            )
            
            if self.package_name in result.output.decode():
                return True
            
            # Check for input monitoring
            result = self.container.exec_run(
                f"adb shell dumpsys input | grep {self.package_name}"
            )
            
            return "InputMethod" in result.output.decode()
            
        except Exception as e:
            logger.error(f"Keylogger detection failed: {e}")
            return False
    
    def _detect_sms_behavior(self) -> bool:
        """Detect SMS interception behavior"""
        try:
            # Check for SMS permissions
            result = self.container.exec_run(
                f"adb shell dumpsys package {self.package_name} | grep RECEIVE_SMS"
            )
            
            return "RECEIVE_SMS" in result.output.decode()
            
        except Exception as e:
            logger.error(f"SMS detection failed: {e}")
            return False
    
    def _detect_network_behavior(self) -> bool:
        """Detect network communication"""
        try:
            # Check for network connections
            result = self.container.exec_run(
                f"adb shell netstat | grep {self.package_name}"
            )
            
            return len(result.output.decode().strip()) > 0
            
        except Exception as e:
            logger.error(f"Network detection failed: {e}")
            return False
    
    def _detect_file_behavior(self) -> bool:
        """Detect file operations"""
        try:
            # Check for file access
            result = self.container.exec_run(
                f"adb shell strace -p $(adb shell pidof {self.package_name}) -e trace=file"
            )
            
            return "open" in result.output.decode() or "write" in result.output.decode()
            
        except Exception as e:
            logger.error(f"File behavior detection failed: {e}")
            return False
    
    def _detect_contact_behavior(self) -> bool:
        """Detect contact access"""
        try:
            # Check for contact permissions
            result = self.container.exec_run(
                f"adb shell dumpsys package {self.package_name} | grep READ_CONTACTS"
            )
            
            return "READ_CONTACTS" in result.output.decode()
            
        except Exception as e:
            logger.error(f"Contact detection failed: {e}")
            return False
    
    def _analyze_network_traffic(self):
        """Analyze network traffic during app execution"""
        try:
            # Start network capture
            self.container.exec_run("tcpdump -i any -w /tmp/network.pcap &")
            
            # Run app for network analysis
            self.container.exec_run(f"adb shell am start -n {self.package_name}/.MainActivity")
            time.sleep(30)
            
            # Stop capture and analyze
            self.container.exec_run("pkill tcpdump")
            
            # Analyze captured traffic
            network_analysis = self._analyze_pcap("/tmp/network.pcap")
            
            self.analysis_results["network_analysis"] = network_analysis
            
        except Exception as e:
            logger.error(f"Network analysis failed: {e}")
    
    def _analyze_pcap(self, pcap_path: str) -> Dict[str, Any]:
        """Analyze PCAP file for suspicious traffic"""
        try:
            # Basic analysis (in production, use proper PCAP analysis tools)
            result = self.container.exec_run(f"tcpdump -r {pcap_path} -n")
            traffic_data = result.output.decode()
            
            # Extract connections
            connections = re.findall(r'IP (\d+\.\d+\.\d+\.\d+)\.(\d+) > (\d+\.\d+\.\d+\.\d+)\.(\d+)', traffic_data)
            
            # Analyze for suspicious patterns
            suspicious_connections = []
            for conn in connections:
                src_ip, src_port, dst_ip, dst_port = conn
                
                # Check for known malicious IPs (example)
                if self._is_suspicious_ip(dst_ip):
                    suspicious_connections.append({
                        "source": f"{src_ip}:{src_port}",
                        "destination": f"{dst_ip}:{dst_port}",
                        "risk": "suspicious_ip"
                    })
            
            return {
                "total_connections": len(connections),
                "suspicious_connections": suspicious_connections,
                "suspicious_count": len(suspicious_connections),
                "traffic_summary": traffic_data[:1000]  # First 1000 chars
            }
            
        except Exception as e:
            logger.error(f"PCAP analysis failed: {e}")
            return {"error": str(e)}
    
    def _is_suspicious_ip(self, ip: str) -> bool:
        """Check if IP is suspicious"""
        # Example suspicious IP patterns (in production, use threat intelligence feeds)
        suspicious_patterns = [
            r'^192\.168\.',  # Private networks (suspicious for banking apps)
            r'^10\.',        # Private networks
            r'^172\.(1[6-9]|2[0-9]|3[0-1])\.',  # Private networks
        ]
        
        for pattern in suspicious_patterns:
            if re.match(pattern, ip):
                return True
        
        return False
    
    def _analyze_file_operations(self):
        """Analyze file operations during app execution"""
        try:
            # Monitor file system changes
            self.container.exec_run(f"adb shell strace -p $(adb shell pidof {self.package_name}) -e trace=file -o /tmp/file_ops.log &")
            
            # Run app
            self.container.exec_run(f"adb shell am start -n {self.package_name}/.MainActivity")
            time.sleep(30)
            
            # Stop monitoring
            self.container.exec_run("pkill strace")
            
            # Analyze file operations
            result = self.container.exec_run("cat /tmp/file_ops.log")
            file_ops = result.output.decode()
            
            # Analyze for suspicious file operations
            suspicious_ops = []
            for line in file_ops.split('\n'):
                if any(op in line for op in ['open', 'write', 'read']):
                    if self._is_suspicious_file_op(line):
                        suspicious_ops.append(line)
            
            self.analysis_results["file_analysis"] = {
                "total_operations": len(file_ops.split('\n')),
                "suspicious_operations": suspicious_ops,
                "suspicious_count": len(suspicious_ops),
                "file_operations_log": file_ops[:1000]  # First 1000 chars
            }
            
        except Exception as e:
            logger.error(f"File analysis failed: {e}")
    
    def _is_suspicious_file_op(self, operation: str) -> bool:
        """Check if file operation is suspicious"""
        suspicious_patterns = [
            r'/data/data/.*/databases/',
            r'/data/data/.*/shared_prefs/',
            r'/sdcard/',
            r'/storage/',
            r'\.db$',
            r'\.xml$',
        ]
        
        for pattern in suspicious_patterns:
            if re.search(pattern, operation):
                return True
        
        return False
    
    def _monitor_api_calls(self):
        """Monitor API calls during app execution"""
        try:
            # Use Frida to monitor API calls
            frida_script = """
            Java.perform(function() {
                // Monitor suspicious API calls
                var suspicious_apis = [
                    'android.app.ActivityManager.getRunningTasks',
                    'android.content.pm.PackageManager.getInstalledPackages',
                    'android.telephony.TelephonyManager.getDeviceId',
                    'android.webkit.WebView.loadUrl',
                    'android.view.WindowManager.addView'
                ];
                
                suspicious_apis.forEach(function(api) {
                    var parts = api.split('.');
                    var className = parts.slice(0, -1).join('.');
                    var methodName = parts[parts.length - 1];
                    
                    try {
                        var clazz = Java.use(className);
                        clazz[methodName].implementation = function() {
                            send({
                                type: 'suspicious_api',
                                api: api,
                                timestamp: new Date().toISOString()
                            });
                            return this[methodName].apply(this, arguments);
                        };
                    } catch(e) {
                        // API not found
                    }
                });
            });
            """
            
            # Save script to container
            self.container.exec_run(f"echo '{frida_script}' > /tmp/frida_script.js")
            
            # Run Frida
            self.container.exec_run(f"frida -U -l /tmp/frida_script.js -f {self.package_name} --no-pause")
            
            # Collect API call data
            api_calls = []
            # In production, collect actual Frida output
            
            self.analysis_results["api_monitoring"] = {
                "monitored_apis": len(SUSPICIOUS_BEHAVIORS),
                "api_calls_detected": api_calls,
                "suspicious_api_count": len(api_calls)
            }
            
        except Exception as e:
            logger.error(f"API monitoring failed: {e}")
    
    def _detect_overlay_attacks(self):
        """Detect overlay attacks specifically"""
        try:
            # Check for overlay windows
            result = self.container.exec_run(
                "adb shell dumpsys window windows | grep -i overlay"
            )
            
            overlay_windows = result.output.decode().split('\n')
            
            # Check for banking app overlays
            banking_overlays = []
            for window in overlay_windows:
                if any(bank in window.lower() for bank in ['chase', 'wells', 'bank', 'citi']):
                    banking_overlays.append(window)
            
            self.analysis_results["overlay_detection"] = {
                "total_overlay_windows": len(overlay_windows),
                "banking_overlays": banking_overlays,
                "overlay_attack_detected": len(banking_overlays) > 0,
                "overlay_risk_score": len(banking_overlays) * 25
            }
            
        except Exception as e:
            logger.error(f"Overlay detection failed: {e}")
    
    def _calculate_risk_score(self):
        """Calculate overall dynamic analysis risk score"""
        total_score = 0
        risk_factors = []
        
        # Behavior analysis risk
        behavior_score = sum(
            behavior["risk_score"] 
            for behavior in self.analysis_results["behavior_analysis"].get("monitored_behaviors", [])
        )
        total_score += behavior_score
        
        if behavior_score > 0:
            risk_factors.append(f"Suspicious behaviors detected: {behavior_score} points")
        
        # Network analysis risk
        network_score = self.analysis_results["network_analysis"].get("suspicious_count", 0) * 10
        total_score += network_score
        
        if network_score > 0:
            risk_factors.append(f"Suspicious network connections: {network_score} points")
        
        # File analysis risk
        file_score = self.analysis_results["file_analysis"].get("suspicious_count", 0) * 5
        total_score += file_score
        
        if file_score > 0:
            risk_factors.append(f"Suspicious file operations: {file_score} points")
        
        # Overlay detection risk
        overlay_score = self.analysis_results["overlay_detection"].get("overlay_risk_score", 0)
        total_score += overlay_score
        
        if overlay_score > 0:
            risk_factors.append(f"Overlay attacks detected: {overlay_score} points")
        
        self.analysis_results["risk_score"] = min(total_score, 100)
        self.analysis_results["risk_factors"] = risk_factors
    
    def _cleanup(self):
        """Clean up resources"""
        try:
            if self.container:
                self.container.stop()
                self.container.remove()
        except Exception as e:
            logger.error(f"Cleanup failed: {e}")

def process_analysis_queue():
    """Process dynamic analysis queue"""
    logger.info("Starting dynamic analysis worker...")
    
    while True:
        try:
            # Get analysis ID from queue
            analysis_id = redis_client.brpop("dynamic_analysis_queue", timeout=1)
            
            if analysis_id:
                analysis_id = analysis_id[1].decode('utf-8')
                logger.info(f"Processing dynamic analysis for {analysis_id}")
                
                # Download APK from MinIO
                apk_path, package_name = download_apk(analysis_id)
                if apk_path:
                    # Perform dynamic analysis
                    analyzer = DynamicAnalyzer()
                    results = analyzer.analyze_apk(apk_path, package_name)
                    
                    # Save results to database
                    save_dynamic_results(analysis_id, results)
                    
                    # Clean up
                    os.remove(apk_path)
                    
                    logger.info(f"Dynamic analysis completed for {analysis_id}")
                
        except Exception as e:
            logger.error(f"Error in dynamic analysis worker: {e}")
            continue

def download_apk(analysis_id: str) -> Tuple[str, str]:
    """Download APK from MinIO and get package name"""
    try:
        # List objects in the analysis directory
        objects = minio_client.list_objects("apk-uploads", prefix=f"{analysis_id}/")
        
        for obj in objects:
            if obj.object_name.endswith('.apk'):
                # Download to temporary file
                temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.apk')
                minio_client.fget_object("apk-uploads", obj.object_name, temp_file.name)
                
                # Extract package name (simplified)
                package_name = "com.example.app"  # In production, extract from APK
                
                return temp_file.name, package_name
        
        return None, None
        
    except Exception as e:
        logger.error(f"Failed to download APK for {analysis_id}: {e}")
        return None, None

def save_dynamic_results(analysis_id: str, results: Dict[str, Any]):
    """Save dynamic analysis results to database"""
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO dynamic_analysis (
                analysis_id, behavior_analysis, network_analysis, file_analysis,
                api_monitoring, overlay_detection, risk_score, risk_factors, created_at
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (analysis_id) DO UPDATE SET
                behavior_analysis = EXCLUDED.behavior_analysis,
                network_analysis = EXCLUDED.network_analysis,
                file_analysis = EXCLUDED.file_analysis,
                api_monitoring = EXCLUDED.api_monitoring,
                overlay_detection = EXCLUDED.overlay_detection,
                risk_score = EXCLUDED.risk_score,
                risk_factors = EXCLUDED.risk_factors,
                updated_at = NOW()
        """, (
            analysis_id,
            json.dumps(results.get("behavior_analysis", {})),
            json.dumps(results.get("network_analysis", {})),
            json.dumps(results.get("file_analysis", {})),
            json.dumps(results.get("api_monitoring", {})),
            json.dumps(results.get("overlay_detection", {})),
            results.get("risk_score", 0),
            json.dumps(results.get("risk_factors", [])),
            datetime.utcnow()
        ))
        
        # Update analysis status
        cursor.execute("""
            UPDATE analyses 
            SET status = 'dynamic_completed', updated_at = NOW()
            WHERE id = %s
        """, (analysis_id,))
        
        conn.commit()
        cursor.close()
        conn.close()
        
    except Exception as e:
        logger.error(f"Failed to save dynamic results for {analysis_id}: {e}")

if __name__ == "__main__":
    process_analysis_queue()
