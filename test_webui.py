# filepath: j:\stable-diffusion-webui-forge-main\stable-diffusion-webui-forge-main\test_webui.py

class TestWebUI(unittest.TestCase):

    @patch('webui.jsonable_encoder')
    def test_handle_exception(self, mock_jsonable_encoder):
        mock_request = MagicMock(spec=Request)
        mock_exception = Exception("Test error")
        mock_exception.detail = "Test detail"
        mock_exception.body = "Test body"
        mock_exception.status_code = 400

        mock_jsonable_encoder.return_value = {
            "error": "Exception",
            "detail": "Test detail",
            "body": "Test body",
            "message": "Test error"
        }

        response = _handle_exception(mock_request, mock_exception)
        self.assertIsInstance(response, JSONResponse)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.content, b'{"error":"Exception","detail":"Test detail","body":"Test body","message":"Test error"}')

    @patch('webui.Api')
    @patch('webui.queue_lock')
    def test_create_api(self, mock_queue_lock, mock_Api):
        mock_app = MagicMock()
        api_instance = create_api(mock_app)
        mock_Api.assert_called_once_with(mock_app, mock_queue_lock)
        self.assertEqual(api_instance, mock_Api.return_value)

    @patch('webui.FastAPI')
    @patch('webui.initialize_util')
    @patch('webui.create_api')
    @patch('webui.script_callbacks')
    @patch('webui.startup_timer')
    @patch('webui.cmd_opts')
    def test_api_only_worker(self, mock_cmd_opts, mock_startup_timer, mock_script_callbacks, mock_create_api, mock_initialize_util, mock_FastAPI):
        mock_cmd_opts.port = 8000
        mock_cmd_opts.subpath = ""
        mock_app = mock_FastAPI.return_value

        api_only_worker()

        mock_FastAPI.assert_called_once_with(exception_handlers={Exception: _handle_exception})
        mock_initialize_util.setup_middleware.assert_called_once_with(mock_app)
        mock_create_api.assert_called_once_with(mock_app)
        mock_script_callbacks.before_ui_callback.assert_called_once()
        mock_script_callbacks.app_started_callback.assert_called_once_with(None, mock_app)
        mock_startup_timer.summary.assert_called_once()
        mock_create_api.return_value.launch.assert_called_once_with(
            server_name=mock_initialize_util.gradio_server_name(),
            port=8000,
            root_path=""
        )

    @patch('webui.shared')
    @patch('webui.ui_tempdir')
    @patch('webui.script_callbacks')
    @patch('webui.ui')
    @patch('webui.progress')
    @patch('webui.ui_extra_networks')
    @patch('webui.initialize_util')
    @patch('webui.startup_timer')
    @patch('webui.cmd_opts')
    @patch('webui.os')
    def test_webui_worker(self, mock_os, mock_cmd_opts, mock_startup_timer, mock_initialize_util, mock_ui_extra_networks, mock_progress, mock_ui, mock_script_callbacks, mock_ui_tempdir, mock_shared):
        mock_cmd_opts.api = True
        mock_cmd_opts.port = 7861
        mock_cmd_opts.subpath = ""
        mock_cmd_opts.no_gradio_queue = False
        mock_cmd_opts.gradio_allowed_path = []
        mock_cmd_opts.tls_keyfile = None
        mock_cmd_opts.tls_certfile = None
        mock_cmd_opts.disable_tls_verify = False
        mock_cmd_opts.gradio_debug = False
        mock_cmd_opts.share = False
        mock_cmd_opts.autolaunch = False
        mock_cmd_opts.webui_is_non_local = False
        mock_shared.opts.clean_temp_dir_at_start = True
        mock_shared.opts.auto_launch_browser = "Remote"
        mock_os.getenv.return_value = '0'

        mock_ui.create_ui.return_value = MagicMock()
        mock_initialize_util.get_gradio_auth_creds.return_value = []

        with patch('webui.canvas_js_root_path', 'mock_path'):
            webui_worker()

        mock_ui_tempdir.cleanup_tmpdr.assert_called_once()
        mock_script_callbacks.before_ui_callback.assert_called_once()
        mock_ui.create_ui.assert_called_once()
        mock_ui.create_ui.return_value.queue.assert_called_once_with(64)
        mock_initialize_util.get_gradio_auth_creds.assert_called_once()
        mock_ui.create_ui.return_value.launch.assert_called_once_with(
            share=False,
            server_name=mock_initialize_util.gradio_server_name(),
            server_port=7861,
            ssl_keyfile=None,
            ssl_certfile=None,
            ssl_verify=False,
            debug=False,
            auth=None,
            inbrowser=True,
            prevent_thread_lock=True,
            allowed_paths=['mock_path'],
            app_kwargs={
                "docs_url": "/docs",
                "redoc_url": "/redoc",
                "exception_handlers": {Exception: _handle_exception},
            },
            root_path=""
        )
        mock_initialize_util.setup_middleware.assert_called()
        mock_progress.setup_progress_api.assert_called()