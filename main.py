import flet as ft
import threading
from downloader import download_url

def main(page: ft.Page):
    page.title = "Video Downloader"
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.padding = 20

    url_input = ft.TextField(label="Enter URL", expand=True)
    progress_bar = ft.ProgressBar(visible=False)
    status_text = ft.Text("")
    path_text = ft.Text("", selectable=True, size=12, color=ft.Colors.GREY)
    last_file = {"path": None}

    perm_handler = ft.PermissionHandler()
    page.overlay.append(perm_handler)

    def open_file(e):
        if last_file["path"]:
            page.launch_url(f"file://{last_file['path']}")

    def copy_path(e):
        if last_file["path"]:
            page.set_clipboard(last_file["path"])
            status_text.value = "Path copied to clipboard"
            status_text.update()

    open_button = ft.ElevatedButton("Open file", icon=ft.Icons.PLAY_ARROW, on_click=open_file, visible=False)
    copy_button = ft.ElevatedButton("Copy path", icon=ft.Icons.CONTENT_COPY, on_click=copy_path, visible=False)

    def update_progress(fraction):
        progress_bar.value = fraction
        status_text.value = str(int(fraction*100)) + "%"
        print("Progress: ", status_text.value)
        progress_bar.update()
        status_text.update()

    def start_download(e):
        try:
            perm_handler.request_permission(ft.PermissionType.STORAGE)
        except Exception:
            pass

        progress_bar.visible = True
        progress_bar.value = 0
        status_text.value = "Starting download..."
        path_text.value = ""
        open_button.visible = False
        copy_button.visible = False
        page.update()

        def download_task():
            try:
                path = download_url(url_input.value, update_progress)
                last_file["path"] = path
                status_text.value = "Download complete!"
                path_text.value = f"Saved to: {path}" if path else "Saved (path unknown)"
                open_button.visible = True
                copy_button.visible = True
            except Exception as e:
                status_text.value = f"Error: {e}"
            page.update()

        threading.Thread(target=download_task, daemon=True).start()
    
    page.add(
        ft.Column(
            expand=True,
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            spacing=20,
            controls=[
                ft.Row(
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        url_input,
                        ft.IconButton(ft.Icons.DOWNLOAD, on_click=start_download),
                    ],
                ),
                progress_bar,
                status_text,
                path_text,
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=10,
                    controls=[open_button, copy_button],
                ),
            ],
        )
    )

ft.run(main)