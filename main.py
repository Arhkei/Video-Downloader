import flet as ft
import threading
from downloader import download_url

def main(page: ft.Page):
    page.title = "Video Downloader"
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.padding = 20

    url_input = ft.TextField(label="Enter URL", width=500)
    progress_bar = ft.ProgressBar(width=400, visible=False)
    status_text = ft.Text("")

    def update_progress(fraction):
        progress_bar.value = fraction
        status_text.value = str(int(fraction*100)) + "%"
        print("Progress: ", status_text.value)
        progress_bar.update()
        status_text.update()

    def start_download(e):
        progress_bar.visible = True
        progress_bar.value = 0
        status_text.value = "Starting download..."
        page.update()

        def download_task():
            try:
                download_url(url_input.value, update_progress)
                status_text.value = "Download complete!"
            except Exception as e:
                status_text.value = f"Error: {e}"
            page.update()
        
        threading.Thread(target=download_task, daemon=True).start()
    
    page.add(
        ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=20,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[
                        url_input,
                        ft.IconButton(ft.Icons.DOWNLOAD, on_click=start_download),
                    ],
                ),
                progress_bar,
                status_text,
            ],
        )
    )

ft.run(main)