import os
import re
import shutil
import subprocess
import threading
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.clock import Clock
from kivy.utils import platform

if platform == 'android':
    from android.permissions import request_permissions, Permission
    request_permissions([
        Permission.READ_EXTERNAL_STORAGE,
        Permission.WRITE_EXTERNAL_STORAGE,
        Permission.READ_MEDIA_IMAGES,
        Permission.READ_MEDIA_VIDEO,
        Permission.READ_MEDIA_AUDIO
    ])


class RaghavUltraEditApp(App):
    def build(self):
        self.title = "Raghav Ultra Auto-Edit"
        root = BoxLayout(orientation='vertical', padding=10, spacing=8)

        banner = Label(
            text="[b]RAGHAV ULTRA AUTO-EDIT ENGINE[/b]",
            markup=True,
            size_hint_y=None,
            height=42,
            font_size='17sp'
        )
        root.add_widget(banner)

        scroll = ScrollView(size_hint=(1, 1))
        form = BoxLayout(orientation='vertical', spacing=8, size_hint_y=None)
        form.bind(minimum_height=form.setter('height'))

        # 1. Media folder + 1,2,3 auto sort
        form.add_widget(Label(
            text="1. Media Folder (0 to 100+ Photos/Videos):",
            size_hint_y=None, height=26, font_size='13sp'
        ))
        folder_row = BoxLayout(orientation='horizontal', spacing=6, size_hint_y=None, height=44)
        self.media_dir_input = TextInput(
            text="/storage/emulated/0/Download/edit_media",
            multiline=False,
            font_size='13sp'
        )
        rename_btn = Button(
            text="1,2,3 Sort",
            size_hint_x=0.32,
            background_color=(0.2, 0.5, 0.9, 1),
            bold=True
        )
        rename_btn.bind(on_press=self.auto_number_media)
        folder_row.add_widget(self.media_dir_input)
        folder_row.add_widget(rename_btn)
        form.add_widget(folder_row)

        # 2. Song file (.mp3 or .mp4)
        form.add_widget(Label(
            text="2. Song File (.mp3 or .mp4 Video Song):",
            size_hint_y=None, height=26, font_size='13sp'
        ))
        self.song_input = TextInput(
            text="/storage/emulated/0/Download/song.mp3",
            multiline=False,
            size_hint_y=None,
            height=44,
            font_size='13sp'
        )
        form.add_widget(self.song_input)

        # 3. Reference video -> DSL code
        form.add_widget(Label(
            text="3. Reference Video (Decode Cuts to Code):",
            size_hint_y=None, height=26, font_size='13sp'
        ))
        ref_row = BoxLayout(orientation='horizontal', spacing=6, size_hint_y=None, height=44)
        self.ref_video_input = TextInput(
            text="/storage/emulated/0/Download/sample_reel.mp4",
            multiline=False,
            font_size='13sp'
        )
        extract_btn = Button(
            text="Decode Style",
            size_hint_x=0.35,
            background_color=(0.8, 0.4, 0.1, 1),
            bold=True
        )
        extract_btn.bind(on_press=self.start_extract_thread)
        ref_row.add_widget(self.ref_video_input)
        ref_row.add_widget(extract_btn)
        form.add_widget(ref_row)

        # 4. 1-Tap Presets
        form.add_widget(Label(
            text="4. Quick Presets:",
            size_hint_y=None, height=26, font_size='13sp'
        ))
        presets_grid = GridLayout(cols=2, spacing=6, size_hint_y=None, height=84)

        p1 = Button(text="Attitude Beat Mix", background_color=(0.3, 0.3, 0.7, 1))
        p1.bind(on_press=lambda x: self.set_preset("1:fl, 2:sh, 3:z, 4:gl, 5:o, 6:fl @ 00:30 / 15s"))

        p2 = Button(text="Emotional Cinematic", background_color=(0.3, 0.3, 0.7, 1))
        p2.bind(on_press=lambda x: self.set_preset("1:f, 2:z, 3:bw, 4:o, 5:f @ 00:45 / 18s"))

        p3 = Button(text="AUTO 1-20 Mix", background_color=(0.3, 0.3, 0.7, 1))
        p3.bind(on_press=lambda x: self.set_preset("AUTO: 1-20 @ 00:15 / 20s"))

        p4 = Button(text="Speed Action", background_color=(0.3, 0.3, 0.7, 1))
        p4.bind(on_press=lambda x: self.set_preset("1:sp2, 2:sl, 3:sh, 4:fl @ 00:20 / 12s"))

        presets_grid.add_widget(p1)
        presets_grid.add_widget(p2)
        presets_grid.add_widget(p3)
        presets_grid.add_widget(p4)
        form.add_widget(presets_grid)

        # 5. Master 1-Line Code Box
        form.add_widget(Label(
            text="5. Master Code (z=Zoom, o=Out, f=Fade, fl=Flash, sh=Shake, bw=B&W, gl=Glitch, sp2=Fast, sl=Slow):",
            size_hint_y=None, height=38, font_size='12sp'
        ))
        self.dsl_input = TextInput(
            text="1:z, 2:fl, 3:sh, 4:o @ 00:30 / 14s",
            multiline=True,
            size_hint_y=None,
            height=105,
            font_size='14sp'
        )
        form.add_widget(self.dsl_input)

        # 6. Resolution & Output
        res_row = BoxLayout(orientation='horizontal', spacing=6, size_hint_y=None, height=44)
        self.res_spinner = Spinner(
            text='720x1280 (Reels)',
            values=('720x1280 (Reels)', '1080x1920 (FHD)', '1280x720 (YT)'),
            size_hint_x=0.42
        )
        self.out_input = TextInput(
            text="/storage/emulated/0/Download/raghav_ultra_edit.mp4",
            multiline=False,
            font_size='12sp'
        )
        res_row.add_widget(self.res_spinner)
        res_row.add_widget(self.out_input)
        form.add_widget(res_row)

        scroll.add_widget(form)
        root.add_widget(scroll)

        self.render_btn = Button(
            text="GENERATE VIDEO NOW",
            size_hint_y=None,
            height=54,
            background_color=(0.05, 0.75, 0.35, 1),
            font_size='16sp',
            bold=True
        )
        self.render_btn.bind(on_press=self.start_render_thread)
        root.add_widget(self.render_btn)

        self.status_label = Label(
            text="Status: Ready!",
            size_hint_y=None,
            height=55,
            font_size='13sp'
        )
        root.add_widget(self.status_label)

        return root

    def set_preset(self, code):
        self.dsl_input.text = code
        self.update_status(f"Loaded: {code}")

    def update_status(self, msg):
        Clock.schedule_once(lambda dt: setattr(self.status_label, 'text', f"Status: {msg}"))

    def get_target_resolution(self):
        val = self.res_spinner.text
        if "1080x1920" in val:
            return 1080, 1920
        elif "1280x720" in val:
            return 1280, 720
        return 720, 1280

    def auto_number_media(self, instance):
        folder = self.media_dir_input.text.strip()
        if not os.path.exists(folder):
            self.update_status("Folder not found! Check path.")
            return
        valid_exts = ('.jpg', '.jpeg', '.png', '.webp', '.mp4', '.mkv', '.mov')
        files = sorted([f for f in os.listdir(folder) if f.lower().endswith(valid_exts)])
        if not files:
            self.update_status("No media files in folder.")
            return

        temp_names = []
        for i, fname in enumerate(files, start=1):
            ext = os.path.splitext(fname)[1].lower()
            tmp_name = f"__tmp_sort_{i:04d}{ext}"
            os.rename(os.path.join(folder, fname), os.path.join(folder, tmp_name))
            temp_names.append((tmp_name, f"{i}{ext}"))

        for tmp_name, final_name in temp_names:
            os.rename(os.path.join(folder, tmp_name), os.path.join(folder, final_name))

        self.update_status(f"Sorted {len(temp_names)} files as 1, 2, 3...")

    def start_extract_thread(self, instance):
        threading.Thread(target=self.extract_style_from_video, daemon=True).start()

    def extract_style_from_video(self):
        ref_path = self.ref_video_input.text.strip()
        if not os.path.exists(ref_path):
            self.update_status("Reference video not found!")
            return
        try:
            self.update_status("Decoding sample video cuts...")
            dur_cmd = [
                "ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", ref_path
            ]
            out_dur = subprocess.check_output(dur_cmd, stderr=subprocess.STDOUT).decode().strip()
            total_dur = min(max(3.0, round(float(out_dur), 1)), 60.0)

            scene_cmd = [
                "ffmpeg", "-i", ref_path,
                "-filter:v", "select='gt(scene,0.3)',showinfo",
                "-f", "null", "-"
            ]
            proc = subprocess.run(scene_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            timestamps = [0.0]
            for line in proc.stderr.splitlines():
                if "pts_time:" in line:
                    m = re.search(r"pts_time:([0-9.]+)", line)
                    if m:
                        t = float(m.group(1))
                        if t - timestamps[-1] >= 0.4:
                            timestamps.append(t)
            timestamps.append(total_dur)

            num_cuts = max(2, min(len(timestamps) - 1, 30))
            fx_pool = ["z", "fl", "sh", "o", "f", "gl"]
            items = [f"{i}:{fx_pool[(i - 1) % len(fx_pool)]}" for i in range(1, num_cuts + 1)]
            dsl_out = f"{', '.join(items)} @ 00:15 / {int(total_dur)}s"
            Clock.schedule_once(lambda dt: setattr(self.dsl_input, 'text', dsl_out))
            self.update_status(f"Decoded {num_cuts} cuts into DSL!")
        except Exception as e:
            self.update_status(f"Decode Error: {str(e)[:90]}")

    def parse_dsl(self, dsl_text):
        config = {
            "song_start": "00:00:00",
            "song_duration": 15.0,
            "clips": []
        }
        fx_map = {
            "z": "zoom_in", "zoom": "zoom_in",
            "o": "zoom_out", "out": "zoom_out",
            "f": "fade", "fade": "fade",
            "fl": "flash", "flash": "flash",
            "sh": "shake", "shake": "shake",
            "bw": "bw", "gray": "bw",
            "gl": "glitch", "glitch": "glitch",
            "sp2": "speed2x", "fast": "speed2x",
            "sl": "slowmo", "slow": "slowmo",
            "n": "normal", "norm": "normal"
        }

        text = dsl_text.strip()
        if not text:
            return config

        clips_part = text
        if "@" in text:
            left_side, right_side = text.split("@", 1)
            clips_part = left_side.strip()
            if "/" in right_side:
                start_raw, dur_raw = right_side.split("/", 1)
                start_clean = start_raw.strip()
                if len(start_clean.split(":")) == 2:
                    start_clean = f"00:{start_clean}"
                config["song_start"] = start_clean
                dur_clean = re.sub(r"[^0-9.]", "", dur_raw)
                if dur_clean:
                    config["song_duration"] = float(dur_clean)
            else:
                start_clean = right_side.strip()
                if len(start_clean.split(":")) == 2:
                    start_clean = f"00:{start_clean}"
                config["song_start"] = start_clean

        total_dur = max(1.0, config["song_duration"])

        if clips_part.upper().startswith("AUTO:"):
            range_str = clips_part.split(":", 1)[1].strip()
            start_n, end_n = [int(x.strip()) for x in range_str.split("-")]
            auto_fx = ["zoom_in", "flash", "shake", "zoom_out", "fade"]
            count = max(1, end_n - start_n + 1)
            each_dur = round(total_dur / count, 2)
            for idx, num in enumerate(range(start_n, end_n + 1)):
                config["clips"].append({
                    "num": num,
                    "dur": max(0.4, each_dur),
                    "fx": auto_fx[idx % len(auto_fx)]
                })
            return config

        items = [x.strip() for x in clips_part.replace("\n", ",").split(",") if x.strip()]
        each_dur = round(total_dur / max(1, len(items)), 2)

        for item in items:
            if ":" in item:
                num_str, code_str = item.split(":", 1)
                clip_num = int(re.sub(r"[^0-9]", "", num_str) or "1")
                fx_code = code_str.strip().lower()
            else:
                clip_num = int(re.sub(r"[^0-9]", "", item) or "1")
                fx_code = "n"

            config["clips"].append({
                "num": clip_num,
                "dur": max(0.4, each_dur),
                "fx": fx_map.get(fx_code, "normal")
            })

        return config

    def find_media_file(self, folder, index):
        valid_exts = ('.jpg', '.jpeg', '.png', '.webp', '.mp4', '.mkv', '.mov')
        if not os.path.exists(folder):
            return None
        files = sorted([f for f in os.listdir(folder) if f.lower().endswith(valid_exts)])
        for f in files:
            name_no_ext = os.path.splitext(f)[0]
            if name_no_ext in (str(index), f"{index:02d}", f"{index:03d}"):
                return os.path.join(folder, f)
        if 0 < index <= len(files):
            return os.path.join(folder, files[index - 1])
        return None

    def start_render_thread(self, instance):
        self.render_btn.disabled = True
        self.update_status("Starting render...")
        threading.Thread(target=self.process_video, daemon=True).start()

    def process_video(self):
        temp_dir = "/storage/emulated/0/Download/.raghav_ultra_tmp"
        try:
            media_folder = self.media_dir_input.text.strip()
            song_path = self.song_input.text.strip()
            out_path = self.out_input.text.strip()
            w, h = self.get_target_resolution()

            cfg = self.parse_dsl(self.dsl_input.text)
            if not cfg["clips"]:
                self.update_status("Error: Empty code!")
                return

            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir, ignore_errors=True)
            os.makedirs(temp_dir, exist_ok=True)
            os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)

            segment_files = []
            total_clips = len(cfg["clips"])

            for idx, clip in enumerate(cfg["clips"]):
                src = self.find_media_file(media_folder, clip["num"])
                if not src:
                    self.update_status(f"Missing media #{clip['num']} in folder!")
                    return

                seg_out = os.path.join(temp_dir, f"seg_{idx:03d}.mp4")
                dur = clip["dur"]
                fx = clip["fx"]
                is_image = src.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))

                bg_blur = f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=20:10[bg];"
                fg_fit = f"[0:v]scale={w}:{h}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1"

                if fx == "zoom_in":
                    fx_filter = f",zoompan=z='min(zoom+0.0025,1.28)':d={int(dur*30)}:s={w}x{h}:fps=30"
                elif fx == "zoom_out":
                    fx_filter = f",zoompan=z='if(lte(zoom,1.0),1.28,max(1.001,zoom-0.0025))':d={int(dur*30)}:s={w}x{h}:fps=30"
                elif fx == "fade":
                    fx_filter = f",fade=t=in:st=0:d=0.3,fade=t=out:st={max(0.1, dur-0.3)}:d=0.3"
                elif fx == "flash":
                    fx_filter = ",eq=brightness=0.45:enable='between(t,0,0.14)'"
                elif fx == "shake":
                    fx_filter = f",scale={int(w*1.08)}:{int(h*1.08)},crop={w}:{h}:'iw/2-(ow/2)+18*sin(t*45)':'ih/2-(oh/2)+18*cos(t*40)'"
                elif fx == "bw":
                    fx_filter = ",hue=s=0,eq=contrast=1.2"
                elif fx == "glitch":
                    fx_filter = ",rgbashift=rh=-6:bh=6:enable='between(t,0,0.22)'"
                elif fx == "speed2x" and not is_image:
                    fx_filter = ",setpts=0.5*PTS"
                elif fx == "slowmo" and not is_image:
                    fx_filter = ",setpts=2.0*PTS"
                else:
                    fx_filter = ""

                filter_complex = f"{bg_blur}{fg_fit}{fx_filter}"

                base_cmd = ["ffmpeg", "-y"]
                if is_image:
                    base_cmd += ["-loop", "1", "-i", src]
                else:
                    base_cmd += ["-i", src]

                base_cmd += [
                    "-filter_complex", filter_complex,
                    "-t", str(dur), "-r", "30"
                ]
                if not is_image:
                    base_cmd += ["-an"]

                base_cmd += [
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                    seg_out
                ]

                self.update_status(f"Clip [{idx+1}/{total_clips}] #{clip['num']} ({fx})...")
                subprocess.run(base_cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                segment_files.append(seg_out)

            concat_txt = os.path.join(temp_dir, "concat.txt")
            with open(concat_txt, "w") as f:
                for seg in segment_files:
                    f.write(f"file '{seg}'\n")

            merged_video = os.path.join(temp_dir, "merged_raw.mp4")
            subprocess.run([
                "ffmpeg", "-y", "-f", "concat", "-safe", "0",
                "-i", concat_txt, "-c", "copy", merged_video
            ], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

            if os.path.exists(song_path):
                self.update_status("Syncing cut song...")
                fade_out_start = max(0.5, cfg["song_duration"] - 1.2)
                af_filter = f"afade=t=in:st=0:d=0.4,afade=t=out:st={fade_out_start}:d=1.2"
                final_cmd = [
                    "ffmpeg", "-y",
                    "-i", merged_video,
                    "-ss", cfg["song_start"], "-i", song_path,
                    "-af", af_filter,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", out_path
                ]
                subprocess.run(final_cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            else:
                shutil.move(merged_video, out_path)

            shutil.rmtree(temp_dir, ignore_errors=True)
            self.update_status(f"DONE! Saved: {out_path}")

        except subprocess.CalledProcessError as cpe:
            err_tail = cpe.stderr.decode(errors='ignore')[-120:] if cpe.stderr else str(cpe)
            self.update_status(f"Render Error: {err_tail}")
        except Exception as e:
            self.update_status(f"Error: {str(e)[:120]}")
        finally:
            Clock.schedule_once(lambda dt: setattr(self.render_btn, 'disabled', False))


if __name__ == "__main__":
    RaghavUltraEditApp().run()
