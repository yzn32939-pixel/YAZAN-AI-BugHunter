import json
import os
import threading

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView

from scanner_mobile import scan
from pdf_report import create_pdf

Window.clearcolor = (0.035, 0.045, 0.04, 1)

GREEN = (0.15, 0.85, 0.45, 1)
DARK = (0.055, 0.07, 0.06, 1)
WHITE = (0.92, 0.95, 0.93, 1)
GREY = (0.55, 0.62, 0.57, 1)
RED = (1, 0.35, 0.35, 1)


class BugHunter(App):

    def build(self):
        self.title = "YAZAN AI BUG HUNTER"

        root = BoxLayout(
            orientation="vertical",
            padding=dp(14),
            spacing=dp(7)
        )

        header = Label(
            text="[b]YAZAN AI[/b]  [color=55DD88]BUG HUNTER[/color]",
            markup=True,
            font_size="23sp",
            color=WHITE,
            size_hint_y=None,
            height=dp(46),
            halign="left"
        )
        root.add_widget(header)

        subtitle = Label(
            text="Website Security Scanner",
            font_size="14sp",
            color=GREY,
            size_hint_y=None,
            height=dp(24),
            halign="left"
        )
        root.add_widget(subtitle)

        section = Label(
            text="[b]SCAN WEBSITE[/b]",
            markup=True,
            color=WHITE,
            font_size="17sp",
            size_hint_y=None,
            height=dp(32),
            halign="left"
        )
        root.add_widget(section)

        self.url = TextInput(
            hint_text="https://example.com",
            multiline=False,
            size_hint_y=None,
            height=dp(48),
            padding=[dp(12), dp(14)],
            background_normal="",
            background_active="",
            background_color=DARK,
            foreground_color=WHITE,
            hint_text_color=GREY,
            cursor_color=GREEN,
            font_size="15sp"
        )
        root.add_widget(self.url)

        self.button = Button(
            text="START SCAN",
            size_hint_y=None,
            height=dp(52),
            background_normal="",
            background_color=GREEN,
            color=(0.02, 0.05, 0.03, 1),
            bold=True,
            font_size="16sp"
        )
        self.button.bind(on_press=self.start_scan)
        root.add_widget(self.button)

        self.pdf_button = Button(
            text="EXPORT PDF",
            size_hint_y=None,
            height=dp(46),
            background_normal="",
            background_color=(0.08, 0.35, 0.20, 1),
            color=WHITE,
            bold=True,
            disabled=True
        )
        self.pdf_button.bind(on_press=self.export_pdf)
        root.add_widget(self.pdf_button)

        self.status = Label(
            text="READY TO SCAN",
            color=GREEN,
            font_size="13sp",
            size_hint_y=None,
            height=dp(30),
            halign="left"
        )
        root.add_widget(self.status)

        result_title = Label(
            text="[b]SCAN RESULTS[/b]",
            markup=True,
            color=WHITE,
            font_size="17sp",
            size_hint_y=None,
            height=dp(35),
            halign="left"
        )
        root.add_widget(result_title)

        scroll = ScrollView(
            do_scroll_x=False,
            bar_width=dp(4)
        )

        self.result = Label(
            text="Your scan results will appear here.",
            color=GREY,
            font_size="13sp",
            markup=True,
            halign="left",
            valign="top",
            size_hint_y=None
        )

        self.result.bind(
            width=lambda instance, value:
            setattr(instance, "text_size", (value, None))
        )
        self.result.bind(
            texture_size=lambda instance, value:
            setattr(instance, "height", value[1] + dp(20))
        )

        scroll.add_widget(self.result)
        root.add_widget(scroll)

        footer = Label(
            text="YAZAN AI BUG HUNTER  |  ANDROID EDITION",
            color=GREY,
            font_size="10sp",
            size_hint_y=None,
            height=dp(22)
        )
        root.add_widget(footer)

        return root

    def start_scan(self, instance):
        target = self.url.text.strip()

        if not target.startswith(("http://", "https://")):
            self.status.text = "PLEASE ENTER A VALID URL"
            self.status.color = RED
            return

        self.button.disabled = True
        self.button.text = "SCANNING..."
        self.status.text = "SCAN IN PROGRESS..."
        self.status.color = GREEN
        self.result.text = "Connecting to website..."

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
                lambda dt: self.show_result(data), 0
            )
        except Exception as error:
            Clock.schedule_once(
                lambda dt: self.show_result(
                    {"error": str(error)}
                ), 0
            )


    def export_pdf(self, instance):
        try:
            pdf_data = create_pdf(
                self.last_scan_data,
                self.last_risk_level,
                self.last_risk_score
            )

            from jnius import autoclass, cast

            PythonActivity = autoclass(
                "org.kivy.android.PythonActivity"
            )
            ContentValues = autoclass(
                "android.content.ContentValues"
            )
            MediaStoreDownloads = autoclass(
                "android.provider.MediaStore$Downloads"
            )
            Intent = autoclass("android.content.Intent")

            activity = PythonActivity.mActivity
            resolver = activity.getContentResolver()

            values = ContentValues()
            MediaColumns = autoclass(
                "android.provider.MediaStore$MediaColumns"
            )
            values.put(
                MediaColumns.DISPLAY_NAME,
                "YAZAN_Security_Report.pdf"
            )
            values.put(
                MediaColumns.MIME_TYPE,
                "application/pdf"
            )
            values.put(
                MediaColumns.RELATIVE_PATH,
                "Download"
            )

            uri = resolver.insert(
                MediaStoreDownloads.EXTERNAL_CONTENT_URI,
                values
            )

            if uri is None:
                raise Exception("Could not create PDF in Downloads")

            stream = resolver.openOutputStream(uri)
            stream.write(pdf_data)
            stream.close()

            # PDF saved successfully. Sharing is optional.
            self.status.text = "PDF EXPORTED SUCCESSFULLY"
            self.status.color = GREEN

            try:
                share_intent = Intent(Intent.ACTION_SEND)
                share_intent.setType("application/pdf")
                parcelable_uri = cast(
                    "android.os.Parcelable",
                    uri
                )
                share_intent.putExtra(
                    Intent.EXTRA_STREAM,
                    parcelable_uri
                )
                share_intent.addFlags(
                    Intent.FLAG_GRANT_READ_URI_PERMISSION
                )

                chooser = Intent.createChooser(
                    share_intent,
                    "Share Security Report"
                )
                activity.startActivity(chooser)
            except Exception:
                pass

        except Exception as error:
            self.status.text = "PDF EXPORT ERROR: " + str(error)
            self.status.color = RED

    def calculate_risk(self, findings):
        weights = {
            "Content-Security-Policy": 3,
            "Strict-Transport-Security": 2,
            "X-Frame-Options": 2,
            "X-Content-Type-Options": 1,
            "Referrer-Policy": 1,
            "Permissions-Policy": 1
        }

        points = 0
        for item in findings:
            weight = weights.get(item.get("header"), 0)
            status = item.get("status")
            quality = item.get("quality", "Review")

            if status == "Missing":
                points += weight
            elif status == "Present" and quality == "Weak":
                points += (weight + 1) // 2

        if points >= 6:
            return "HIGH", points
        elif points >= 3:
            return "MEDIUM", points
        return "LOW", points

    def show_result(self, data):
        self.button.disabled = False
        self.button.text = "START SCAN"

        if "error" in data:
            self.status.text = "SCAN FAILED"
            self.status.color = RED
            self.result.text = str(data["error"])
            return

        self.last_scan_data = data
        findings = data.get("findings", [])
        present = sum(
            1 for item in findings
            if item.get("status") == "Present"
        )
        missing = len(findings) - present
        risk_level, risk_points = self.calculate_risk(findings)

        risk_color = {
            "HIGH": "FF6666",
            "MEDIUM": "FFCC66",
            "LOW": "55DD88"
        }.get(risk_level, "FFFFFF")
        data["risk_level"] = risk_level
        data["risk_score"] = risk_points
        data["risk_max_score"] = 10
        self.last_risk_level = risk_level
        self.last_risk_score = risk_points
        self.pdf_button.disabled = False

        lines = [
            "[b][color=55DD88]SCAN COMPLETED[/color][/b]",
            "",
            "[b]SCAN INFORMATION[/b]",
            "TARGET: " + str(data.get("target", "")),
            "HTTP STATUS: " + str(data.get("status_code", "Unknown")),
            "TOTAL CHECKS: " + str(len(findings)),
            "",
            "[b][color=55DD88]PRESENT: " + str(present) + "[/color][/b]",
            "[b][color=FF6666]MISSING: " + str(missing) + "[/color][/b]",
            "",
            "[b]SECURITY RISK ASSESSMENT[/b]",
            "[b][color=" + risk_color + "]HEADER CONFIGURATION RISK: " + risk_level + "[/color][/b]",
            "RISK SCORE: " + str(risk_points) + "/10",
            "",
            "[b]SECURITY CHECK DETAILS[/b]",
            "--------------------------"
        ]

        report_only = data.get("csp_report_only")
        if report_only:
            lines.extend([
                "",
                "[b]CSP REPORT-ONLY POLICY[/b]",
                "[color=FFCC66]DETECTED - MONITORING ONLY[/color]"
            ])

        quality_counts = {
            "Valid": 0,
            "Weak": 0,
            "Review": 0
        }

        for item in findings:
            quality = item.get("quality", "Review")
            if quality in quality_counts:
                quality_counts[quality] += 1

        lines.extend([
            "",
            "[b]HEADER QUALITY SUMMARY[/b]",
            "[color=55DD88]VALID: " + str(quality_counts["Valid"]) + "[/color]",
            "[color=FF6666]WEAK: " + str(quality_counts["Weak"]) + "[/color]",
            "[color=FFCC66]REVIEW: " + str(quality_counts["Review"]) + "[/color]",
            "",
            "[b]HEADER ASSESSMENT DETAILS[/b]"
        ])

        for item in findings:
            name = str(item.get("header", "Unknown"))
            status = item.get("status", "Unknown")
            quality = item.get("quality", "Review")
            details = item.get("details", "Manual review recommended.")
            value = item.get("value") or "(not present)"

            if status == "Missing":
                lines.append(
                    "[color=FF6666][MISSING] NOT PRESENT[/color]  " + name
                )
            else:
                color = {
                    "Valid": "55DD88",
                    "Weak": "FF6666",
                    "Review": "FFCC66"
                }.get(quality, "FFFFFF")

                lines.append(
                    "[color=" + color + "][" + quality.upper() + "][/color]  " + name
                )

            lines.append("  " + str(details))
            lines.append("  ORIGINAL VALUE: " + str(value))

        try:
            report_path = os.path.join(
                self.user_data_dir,
                "report.json"
            )

            with open(report_path, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=4)

            lines.extend([
                "",
                "[color=55DD88]REPORT SAVED SUCCESSFULLY[/color]"
            ])

        except Exception as error:
            lines.append("REPORT SAVE ERROR: " + str(error))

        self.status.text = "SCAN COMPLETED"
        self.status.color = GREEN
        self.result.text = "\n".join(lines)


BugHunter().run()
