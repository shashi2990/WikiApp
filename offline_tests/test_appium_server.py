"""Process orchestration tests with mocked process, network and clock."""
import io
import subprocess
import unittest
from unittest.mock import Mock, patch

from driver import appium_server


class AppiumServerTests(unittest.TestCase):
    def test_port_collision_does_not_launch_process(self):
        with patch("socket.socket") as socket_factory, patch("subprocess.Popen") as popen:
            socket_factory.return_value.__enter__.return_value.bind.side_effect = OSError("occupied")
            with self.assertRaisesRegex(RuntimeError, "4723"):
                appium_server.start_appium_server()
            popen.assert_not_called()

    def test_unexpected_status_documents_are_retried(self):
        process = Mock()
        process.poll.return_value = None
        responses = [b"[]", b'{"value":null}', b'{"value":{"ready":false}}', b'{"value":{"ready":true}}']
        with patch("socket.socket"), patch("subprocess.Popen", return_value=process), \
                patch("time.sleep"), \
                patch.object(appium_server, "urlopen", side_effect=[io.BytesIO(x) for x in responses]) as get:
            self.assertIs(appium_server.start_appium_server(), process)
            self.assertEqual(get.call_count, 4)

    def test_child_exit_after_ready_is_not_accepted(self):
        process = Mock()
        process.poll.side_effect = [None, 1, 1]
        with patch("socket.socket"), patch("subprocess.Popen", return_value=process), \
                patch.object(appium_server, "urlopen", return_value=io.BytesIO(b'{"value":{"ready":true}}')):
            with self.assertRaisesRegex(RuntimeError, "exited"):
                appium_server.start_appium_server()
            process.terminate.assert_not_called()

    def test_startup_timeout_stops_child(self):
        process = Mock()
        process.poll.return_value = None
        with patch("socket.socket"), patch("subprocess.Popen", return_value=process), \
                patch.object(appium_server, "urlopen", side_effect=OSError), \
                patch("time.monotonic", side_effect=[0, 0, 31]), patch("time.sleep"):
            with self.assertRaises(TimeoutError):
                appium_server.start_appium_server()
            process.terminate.assert_called_once()
            process.wait.assert_called_once_with(timeout=5)

    def test_shutdown_escalates_to_kill_after_timeout(self):
        process = Mock()
        process.poll.return_value = None
        process.wait.side_effect = [subprocess.TimeoutExpired("appium", 5), 0]
        appium_server.stop_appium_server(process)
        process.terminate.assert_called_once()
        process.kill.assert_called_once()
        self.assertEqual(process.wait.call_count, 2)
