import os
import sys
import unittest
import tempfile
import shutil
from unittest.mock import patch, MagicMock, Mock

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '.')))

from agents.simulation_planner import SimulationPlanner
from agents.job_executor import JobExecutor
from agents.file_manager import FileManager
from config.config import Config

# Mock the required dependencies
class MockJobScheduler:
    def get_job_status(self, job_id):
        return "COMPLETED"

class MockNotificationAgent:
    def send_notification(self, job_id, status, message=""):
        print(f"Notification - Job {job_id}: {status} - {message}")

class TestSimulationPlanner(unittest.TestCase):
    def setUp(self):
        # Mock the autogen dependencies
        self.mock_agent = MagicMock()
        self.mock_agent.initiate_chat = MagicMock()
        with patch('autogen.AssistantAgent', return_value=self.mock_agent):
            self.planner = SimulationPlanner()
    
    def test_plan_simulation(self):
        # Test with a simple request
        request = "Run a quantum harmonic oscillator simulation"
        plan = self.planner.plan_simulation(request)
        
        # Verify the plan has required fields
        self.assertIn('simulation_type', plan)
        self.assertIn('packages', plan)
        self.assertIn('parameters', plan)
        print("✓ SimulationPlanner test passed")

class TestJobExecutor(unittest.TestCase):
    def setUp(self):
        self.job_scheduler = MockJobScheduler()
        self.notification_agent = MockNotificationAgent()
        self.executor = JobExecutor(self.job_scheduler, self.notification_agent)
        self.test_job_id = "test_job_123"
        self.test_script = "println(\"Hello, Julia!\")"
        
    @patch('subprocess.Popen')
    def test_execute_simulation(self, mock_popen):
        # Setup mock
        mock_process = MagicMock()
        mock_process.communicate.return_value = (b"Simulation complete", b"")
        mock_process.returncode = 0
        mock_popen.return_value = mock_process
        
        # Test execution
        result = self.executor.execute_simulation(self.test_job_id, self.test_script)
        
        # Verify
        self.assertTrue(result['success'])
        self.assertEqual(result['job_id'], self.test_job_id)
        print("✓ JobExecutor test passed")

class TestFileManager(unittest.TestCase):
    def setUp(self):
        self.file_manager = FileManager()
        self.test_job_id = "test_job_123"
        self.test_files = ["result1.txt", "plot.png"]
        
        # Create test directory and files
        self.test_dir = os.path.join(Config.WORK_DIR, f"job_{self.test_job_id}")
        os.makedirs(self.test_dir, exist_ok=True)
        for f in self.test_files:
            with open(os.path.join(self.test_dir, f), 'w') as fh:
                fh.write("test content")
    
    def tearDown(self):
        # Clean up test files
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    @patch('utils.cloud_storage_manager.CloudStorageManager')
    def test_upload_results(self, mock_storage):
        # Setup mock
        mock_storage.return_value.upload_file.return_value = {
            'success': True,
            'file_url': 'http://example.com/test'
        }
        
        # Test upload
        result = self.file_manager.upload_results(self.test_job_id)
        
        # Verify
        self.assertTrue(result['success'])
        print("✓ FileManager test passed")

def test_agent_interaction():
    """Test interaction between agents"""
    print("\nTesting agent interaction...")
    
    try:
        # Initialize mock dependencies
        job_scheduler = MockJobScheduler()
        notification_agent = MockNotificationAgent()
        
        # Initialize agents
        planner = SimulationPlanner()
        executor = JobExecutor(job_scheduler, notification_agent)
        file_manager = FileManager()
        
        # Test planning
        request = "Run a simple harmonic oscillator simulation"
        plan = planner.plan_simulation(request)
        print(f"Plan created: {plan.get('simulation_type', 'N/A')}")
        
        # Test execution (mocked)
        with patch('subprocess.Popen') as mock_popen:
            mock_process = MagicMock()
            mock_process.communicate.return_value = (b"Simulation complete", b"")
            mock_process.returncode = 0
            mock_popen.return_value = mock_process
            
            job_id = "test_job_123"
            result = executor.execute_simulation(job_id, "test_script.jl")
            print(f"Execution result: {result.get('status', 'N/A')}")
        
        print("✓ Agent interaction test completed")
        
    except Exception as e:
        print(f"Error in agent interaction test: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("Running agent tests...\n")
    
    # Create a temporary directory for test files
    Config.WORK_DIR = tempfile.mkdtemp(prefix="test_physics_sim_")
    print(f"Using temporary directory: {Config.WORK_DIR}")
    
    try:
        # Run unit tests
        unittest.main(argv=['first-arg-is-ignored'], exit=False, verbosity=2)
        
        # Run integration test
        test_agent_interaction()
        
    finally:
        # Clean up
        if os.path.exists(Config.WORK_DIR):
            shutil.rmtree(Config.WORK_DIR)
        
    print("\nAll tests completed!")