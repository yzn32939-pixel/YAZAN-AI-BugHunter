import json
import os
import threading

from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.core.window import Window

from scanner_mobile import scan

Window.clearcolor = (0.025, 0.035, 0.03, 1)

GREEN = (0.1, 0.9, 0.4, 1)
DARK = (0.04, 0.08, 0.06, 1)


class BugHunter(App):

    def build(self):
        root = BoxLayout(
            orientation="vertical",
            padding=20,
            spacing=15
        )

        title = Label(
            text="[b]YAZAN AI[/b]\nBUG HUNTER",
            markup=True,
            font_size=30,
            color=GREEN,
            size_hint_y=0.22
        )
        root.add_widget(title)

        subtitle = Label(
            text="ANDROID SECURITY EDITION",
            font_size=13,
            color=GREEN,
            size_hint_y=0.08
        )
        root.add_widget(subtitle)

        self.url = TextInput(
            hint_text="Enter website URL...",
            multiline=False,
            size_hint_y=0.12,
            background_color=DARK,
            foreground_color=GREEN
        )
        root.add_widget(self.url)

        self.button = Button(
            text="START SECURITY SCAN",
            size_hint_y=0.13,
            background_normal="",
            background_color=GREEN,
            color=(0, 0, 0, 1),
            bold=True
        )
        self.button.bind(on_press=self.start_scan)
        root.add_widget(self.button)

        self.result = Label(
            text="SYSTEM READY",
            color=GREEN,
            font_size=14,
            halign="left",
            valign="top"
        )
        self.result.bind(
            size=lambda instance, value:
            setattr(instance, "text_size", value)
        )
        root.add_widget(self.result)

        return root

    def start_scan(self, instance):
        target = self.url.text.strip()

        if not target.startswith(("http://", "https://")):
            self.result.text = "Enter a valid website URL"
            return

        self.button.disabled = True
        self.button.text = "SCANNING..."
        self.result.text = "SCAN IN PROGRESS..."

        thread = threading.Thread(
            target=self.run_scan,
            args=(target,),
            daemon=True
        )
        thread.start()

    def run_scan(self, target):
        try:
            data = scan(target)
            Clock.schedule_once(
                lambda dt: self.show_result(data),
                0
            )
        except Exception as error:
            Clock.schedule_once(
                lambda dt: self.show_result({"error": str(error)}),
                0
            )

    def show_result(self, data):
        self.button.disabled = False
        self.button.text = "START SECURITY SCAN"

        if "error" in data:
            self.result.text = "SCAN ERROR:\n" + str(data["error"])
            return

        lines = [
            "SCAN COMPLETED",
            "Target: " + data["target"],
            "Status: " + str(data["status_code"]),
            ""
        ]

        for item in data["findings"]:
            lines.append(
                item["header"] + ": " + item["status"]
            )

        try:
            report_path = os.path.join(
                self.user_data_dir,
                "report.json"
            )

            with open(report_path, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=4)

            lines.append("\nReport saved successfully")

        except Exception as error:
            lines.append("\nReport save error: " + str(error))

        self.result.text = "\n".join(lines)


BugHunter().run()

