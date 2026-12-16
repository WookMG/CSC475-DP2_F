from src.audio_loader import Audio, load_audio
from src.tempo_beat_estimation import estimate_method
from src.beat_saber import create_wip
from PySide6 import QtCore, QtGui, QtWidgets

import sys
import numpy as np
import librosa
import pyqtgraph as pg
import sounddevice as sd

METHODS = ["madmom", "librosa", "stem"]
DIALOG_STYLE = """
QDialog {background: #121212;}
QLabel {color: #e0e0e0;}
QLabel#heading {color: #8a8a8a; font-size: 11px; font-weight: bold;}
QLineEdit, QDoubleSpinBox, QListWidget {
    background: #1c1c1c;
    color: #ffffff;
    border: 1px solid #333333;
    padding: 5px 8px;
    selection-background-color: #ffffff;
    selection-color: #000000;
}
QLineEdit:focus, QDoubleSpinBox:focus, QListWidget:focus {border: 1px solid #ffffff;}
QListWidget {padding: 4px; outline: none;}
QListWidget::item {padding: 5px 8px;}
QListWidget::item:hover {background: #262626;}
QListWidget::item:selected {background: #ffffff; color: #000000;}
QPushButton {
    background: #2a2a2a;
    color: #ffffff;
    border: 1px solid #3a3a3a;
    padding: 6px 14px;
}
QPushButton:hover {background: #353535;}
QPushButton:pressed {background: #202020;}
QPushButton:disabled {background: #181818; color: #606060;}
QPushButton[primary="true"] {background: #e0e0e0; color: #000000; border: 1px solid #ffffff; font-weight: bold;}
QPushButton[primary="true"]:hover {background: #ffffff;}
QPushButton[primary="true"]:pressed {background: #bdbdbd;}
QPushButton[primary="true"]:disabled {background: #181818; color: #606060; border: 1px solid #3a3a3a;}
"""

class Estimate(QtCore.QThread):
    done = QtCore.Signal(str, object)
    failed = QtCore.Signal(str, str)

    def __init__(self, audio):
        super().__init__()
        self.audio = audio
    
    def run(self):
        for m in METHODS:
            try:
                self.done.emit(m, estimate_method(m, self.audio))
            except Exception as e:
                self.failed.emit(m, str(e))

def button(text, row, primary=False):
        button = QtWidgets.QPushButton(text)
        button.setAutoDefault(False)
        button.setFocusPolicy(QtCore.Qt.NoFocus)
        button.setProperty("primary", primary)
        row.addWidget(button)
        return button

def separator():
    line = QtWidgets.QFrame()
    line.setFrameShape(QtWidgets.QFrame.Shape.HLine)
    line.setFrameShadow(QtWidgets.QFrame.Shadow.Plain)
    line.setFixedHeight(2)
    line.setStyleSheet("border: none; border-top: 1px solid #202020; border-bottom: 1px solid #404040;")
    return line

def make_form():
    form = QtWidgets.QFormLayout()
    form.setHorizontalSpacing(14)
    form.setVerticalSpacing(10)
    form.setLabelAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
    form.setFieldGrowthPolicy(QtWidgets.QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
    return form

def make_layout(dialog, width):
    dialog.setStyleSheet(DIALOG_STYLE)
    dialog.setMinimumWidth(width)
    layout = QtWidgets.QVBoxLayout(dialog)
    layout.setContentsMargins(18, 18, 18, 18)
    layout.setSpacing(14)
    return layout

class EstimationWindow(QtWidgets.QDialog):
    def __init__(self, parent):
        super().__init__(parent, QtCore.Qt.Tool)
        self.setWindowTitle("Estimate BPM")

        layout = make_layout(self, 380)

        form = make_form()
        self.bpm_field = self.number(50, 450, 3, 1.0)
        form.addRow("BPM", self.bpm_field)
        self.offset_field = self.number(-60, 60, 3, 0.001)
        form.addRow("Music offset", self.offset_field)
        layout.addLayout(form)

        row = QtWidgets.QHBoxLayout()
        row.addWidget(QtWidgets.QLabel("Change BPM"))
        for text, mult in (("2x", 2.0), ("½", 0.5)):
            bpm_button = button(text, row)
            bpm_button.setFixedWidth(75)
            bpm_button.clicked.connect(lambda _=False, m=mult: self.multiply_bpm(m))
        row.addStretch()
        layout.addLayout(row)

        row = QtWidgets.QHBoxLayout()
        row.addWidget(QtWidgets.QLabel("Move first beat"))
        for text, beats in (("▲ 1", -1), ("▲ ½", -0.5), ("▼ ½", 0.5), ("▼ 1", 1)):
            beat_button = button(text, row)
            beat_button.setFixedWidth(75)
            beat_button.clicked.connect(lambda _=False, b=beats: parent.move_first_beat(b))
        row.addStretch()
        layout.addLayout(row)

        layout.addWidget(separator())

        layout.addWidget(QtWidgets.QLabel("BPM Estimation Results"), alignment=QtCore.Qt.AlignCenter)
        self.results_list = QtWidgets.QListWidget()
        layout.addWidget(self.results_list)

        row = QtWidgets.QHBoxLayout()
        self.apply_button = button("Apply BPM", row)
        self.estimate_button = button("Estimate BPM", row)
        layout.addLayout(row)

    def multiply_bpm(self, multiplier):
        self.bpm_field.setValue(self.bpm_field.value() * multiplier)
        
    def number(self, lo, hi, decimals, step):
        box = QtWidgets.QDoubleSpinBox()
        box.setRange(lo, hi)
        box.setDecimals(decimals)
        box.setSingleStep(step)
        return box

class ExportWindow(QtWidgets.QDialog):
    def __init__(self, parent):
        super().__init__(parent, QtCore.Qt.Tool)
        self.setWindowTitle("Export to WIP Folder")
        layout = make_layout(self, 440)

        form = make_form()
        self.song_title = QtWidgets.QLineEdit()
        self.song_title.setValidator(QtGui.QRegularExpressionValidator(QtCore.QRegularExpression(r'[^\\/:*?"<>|]*')))
        form.addRow("Song Title", self.song_title)
        self.subtitle = QtWidgets.QLineEdit()
        form.addRow("Subtitle", self.subtitle)
        self.author = QtWidgets.QLineEdit()
        form.addRow("Author", self.author)
        self.creator = QtWidgets.QLineEdit()
        form.addRow("Creator", self.creator)
        layout.addLayout(form)

        layout.addWidget(separator())

        folder_form = make_form()
        browse = QtWidgets.QHBoxLayout()
        browse.setSpacing(6)
        self.folder = QtWidgets.QLineEdit()
        self.folder.setPlaceholderText("Select your WIPs folder")
        browse.addWidget(self.folder)
        self.folder_button = button("Browse...", browse)
        self.folder_button.clicked.connect(self.browse)
        folder_form.addRow("Folder", browse)
        layout.addLayout(folder_form)

        row = QtWidgets.QHBoxLayout()
        row.addStretch()
        self.export_button = button("Export", row)
        layout.addLayout(row)

    def browse(self):
        folder = QtWidgets.QFileDialog.getExistingDirectory(self, "Select WIPs folder", self.folder.text())
        if folder: self.folder.setText(folder)

class TimeScroll(pg.ViewBox):
    wheeled = QtCore.Signal(float, bool)

    def wheelEvent(self, event, axis=None):
        self.wheeled.emit(event.delta() / 120, bool(event.modifiers() & QtCore.Qt.ControlModifier))
        event.accept()
    
class Window(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Saber Editor")
        
        self.audio = None
        self.stream = None
        self.loudest = 1.0
        self.bpm = 120.0
        self.offset = 0.0
        self.lead = 0

        self.worker = None
        self.playback_pos = 0
        self.results = {}
        self.beat_times = np.zeros(0)
        self.downbeat = 0

        self.music_volume = 0.5
        self.click_volume = 1.5
        self.click_on = True
        
        bar = self.menuBar()

        file_menu = bar.addMenu("&File")
        self.open_file_action = self.action(file_menu, "&Open File...", self.open_file, QtGui.QKeySequence.StandardKey.Open)
        self.recent_menu = file_menu.addMenu("Open &Recent")
        self.update_recent()
        file_menu.addSeparator()
        self.action(file_menu, "&Export Audio...", self.show_export_window, "Ctrl+E")
        file_menu.addSeparator()
        self.action(file_menu, "&Exit", self.close, "Ctrl+Q")

        tempo_menu = bar.addMenu("&Tempo")
        self.action(tempo_menu, "&Adjust Tempo...", self.show_estimation_window, "Ctrl+T")

        audio_menu = bar.addMenu("&Audio")
        self.action(audio_menu, "&Play / Pause", self.play_toggle, "Space")
        click = audio_menu.addAction("&Click Track")
        click.setCheckable(True)
        click.setChecked(self.click_on)
        click.toggled.connect(lambda on: setattr(self, "click_on", on))
        audio_menu.addSeparator()
        volume_menu = audio_menu.addMenu("&Volume")
        self.add_volume_box(volume_menu, "Music", "music_volume")
        self.add_volume_box(volume_menu, "Click", "click_volume")    

        self.estimation_window = EstimationWindow(self)
        self.bpm_field = self.estimation_window.bpm_field
        self.bpm_field.setValue(self.bpm)
        self.bpm_field.valueChanged.connect(self.on_bpm)
        self.offset_field = self.estimation_window.offset_field
        self.offset_field.valueChanged.connect(self.on_offset)
        self.estimation_window.estimate_button.clicked.connect(self.estimate)
        self.estimation_window.apply_button.clicked.connect(self.apply_result)
        self.estimation_window.results_list.itemDoubleClicked.connect(self.apply_result)

        self.export_window = ExportWindow(self)
        self.title_field = self.export_window.song_title
        self.sub_title_field = self.export_window.subtitle
        self.author_field = self.export_window.author
        self.creator_field = self.export_window.creator
        self.out_folder_field = self.export_window.folder
        self.export_window.export_button.clicked.connect(self.export)

        self.main = QtWidgets.QWidget(self)
        self.main.setStyleSheet("background: black;")
        self.main_layout = QtWidgets.QGridLayout(self.main)

        self.plot = pg.PlotWidget(viewBox=TimeScroll())
        self.plot.hideAxis("bottom")
        self.plot.hideAxis("left")
        self.plot.invertY(True)
        self.plot.setMouseEnabled(x=False, y=False)
        self.plot.setMenuEnabled(False)
        self.plot.hideButtons()
        self.plot.getViewBox().wheeled.connect(self.on_wheel)

        self.tiles = []
        self.tile_size = 0
        self.grid = pg.PlotCurveItem(pen=pg.mkPen((255, 255, 255, 90)))
        self.measures = pg.PlotCurveItem(pen=pg.mkPen((255, 255, 255, 220)))
        self.labels = []
        self.playhead = pg.InfiniteLine(angle=0, span=(1/3, 2/3), pen=pg.mkPen("g", width=3))
        for item in (self.grid, self.measures, self.playhead):
            self.plot.addItem(item)
        self.plot.scene().sigMouseClicked.connect(self.go_to_sample)
        view = self.plot.getViewBox()
        view.sigYRangeChanged.connect(self.draw_wave)
        view.sigResized.connect(self.draw_wave)
        self.setAcceptDrops(True)
        self.plot.setAcceptDrops(False)

        self.hud = QtWidgets.QLabel()
        self.hud.setAttribute(QtCore.Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.hud.setStyleSheet("background: rgba(0, 0, 0, 188); margin-bottom: 12px; font-size: 14px;")

        self.scrollbar = QtWidgets.QScrollBar(QtCore.Qt.Orientation.Vertical)
        self.scrollbar.valueChanged.connect(self.on_scrollbar)
        self.scrollbar.setStyleSheet("""
                        QScrollBar:vertical{background: #141414;}
                        QScrollBar::handle:vertical{background: #505050; min-height: 35px;}
                        QScrollBar::handle:vertical:hover{background: #707070;}
                        QScrollBar::handle:vertical:pressed{background: #909090;}
                        QScrollBar::add-page:vertical,
                        QScrollBar::sub-page:vertical{background: #141414;}""")
        
        self.main_layout.addWidget(self.plot, 0, 0)
        self.main_layout.addWidget(self.hud, 0, 0, QtCore.Qt.AlignmentFlag.AlignBottom | QtCore.Qt.AlignmentFlag.AlignHCenter)
        self.main_layout.addWidget(self.scrollbar, 0, 1)

        self.clear_results()
        self.placeholder = QtWidgets.QLabel("Saber Editor\n\nPlease drag or import an audio file\n(.mp3 .wav .ogg .flac)")
        self.placeholder.setAlignment(QtCore.Qt.AlignCenter)
        self.placeholder.setStyleSheet("background: #0b0b0b; color: #999; font-size: 20px;")
        
        self.stack = QtWidgets.QStackedWidget()
        self.stack.addWidget(self.placeholder)
        self.stack.addWidget(self.main)
        self.setCentralWidget(self.stack)

        self.timer = QtCore.QTimer(self, interval=16)
        self.timer.timeout.connect(self.move_playhead)
        self.timer.start()

        self.statusBar().setStyleSheet("background: black; color: #ffffff;")

    def action(self, menu, text, slot, shortcut=None):
        action = menu.addAction(text)
        action.triggered.connect(lambda _=False: slot())
        if shortcut: action.setShortcut(QtGui.QKeySequence(shortcut))
        
        return action
    
    def add_volume_box(self, menu, label, attribute):
        widget = QtWidgets.QWidget()
        row = QtWidgets.QHBoxLayout(widget)
        row.addWidget(QtWidgets.QLabel(label))
        box = QtWidgets.QSpinBox()
        box.setRange(0, 300)
        box.setSuffix("%")
        box.setValue(round(getattr(self, attribute) * 100))
        box.valueChanged.connect(lambda v: setattr(self, attribute, v / 100))
        row.addWidget(box)
        item = QtWidgets.QWidgetAction(menu)
        item.setDefaultWidget(widget)
        menu.addAction(item)
    
    def show_estimation_window(self):
        self.estimation_window.show()
        self.estimation_window.raise_()

    def show_export_window(self):
        self.export_window.show()
        self.export_window.raise_()

    def open_file(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Open", "", "Audio (*.mp3 *.wav *.ogg *.flac)")
        if path:
            self.open_path(path)

    def open_path(self, path):
        other_paths = [p for p in self.recent_files() if p != path]
        try:
            audio = load_audio(path)
        except Exception as e:
            QtWidgets.QMessageBox.warning(self, "Could not open file", f"{path}\n\n{e}")
            self.save_recent(other_paths)
            return
        self.load(audio)
        self.save_recent([path] + other_paths)

    def recent_files(self):
        return QtCore.QSettings("SaberEditor", "gui").value("recent", [], type=list)
    
    def save_recent(self, paths):
        QtCore.QSettings("SaberEditor", "gui").setValue("recent", paths[:8])
        self.update_recent()
    
    def update_recent(self):
        self.recent_menu.clear()
        paths = self.recent_files()
        for path in paths:
            action = self.recent_menu.addAction(path.replace("&", "&&"))
            action.triggered.connect(lambda _=False, p=path: self.open_path(p))

    def load(self, audio: Audio):
        if self.stream:
            self.stream.close()
        self.audio = audio
        self.stack.setCurrentWidget(self.main)
        self.playback_pos = 0
        self.downbeat = 0
        self.clear_results()
        self.loudest = max(float(np.abs(audio.samples).max()), 1e-9)
        self.tile_size = 0

        self.plot.setLimits(xMin=-1.5, xMax=1.5, yMin=-100, yMax=len(audio.samples) / audio.srate + 100)
        self.plot.setXRange(-1.5, 1.5, padding=0)
        self.stream = sd.OutputStream(samplerate=audio.srate, channels=1, dtype="float32", callback=self.callback)
        self.follow(span=4 * 240 / self.bpm)
        self.redraw()
        self.draw_wave()

    def dragEnterEvent(self, event):
        urls = event.mimeData().urls()
        busy = self.worker is not None and self.worker.isRunning()
        if not busy and urls and urls[0].toLocalFile().lower().endswith((".mp3", ".wav", ".ogg", ".flac")):
            event.acceptProposedAction()

    def dropEvent(self, event):
        path = event.mimeData().urls()[0].toLocalFile()
        self.open_path(path)
        event.acceptProposedAction()
    
    def export(self):
        if self.audio is None: return
        properties = {
            "name": self.title_field.text(),
            "sub_name": self.sub_title_field.text(),
            "author": self.author_field.text(),
            "creator": self.creator_field.text(),
            "bpm": self.bpm
        }

        try:
            create_wip(self.audio, self.offset, properties, self.out_folder_field.text())
        except Exception as e:
            QtWidgets.QMessageBox.warning(self.export_window, "Export failed", str(e))
            return
        self.export_window.hide()
        self.statusBar().showMessage("Exported successfully", 3000)

    def estimate(self):
        if self.audio is None: return
        self.clear_results()
        self.estimation_window.estimate_button.setEnabled(False)
        self.open_file_action.setEnabled(False)
        self.recent_menu.setEnabled(False)
        self.worker = Estimate(self.audio)
        self.worker.done.connect(self.on_result)
        self.worker.failed.connect(self.on_error)
        self.worker.finished.connect(self.on_finished)
        self.worker.start()

    def clear_results(self, status=""):
        self.results = {}
        self.estimation_window.results_list.clear()
    
    def add_item(self, text, method=None):
        item = QtWidgets.QListWidgetItem(f"#{self.estimation_window.results_list.count() + 1} | {text}")
        item.setData(QtCore.Qt.UserRole, method)
        self.estimation_window.results_list.addItem(item)
        
    def on_result(self, method, result):
        self.results[method] = result
        self.add_item(f"{float(result.rounded_bpm):.2f} BPM | {method}", method)
        if len(self.results) == 1:
            self.estimation_window.results_list.setCurrentRow(self.estimation_window.results_list.count() - 1)
    
    def on_error(self, method, message):
        self.add_item(f"{method} failed: {message}")
    
    def apply_result(self, *_):
        item = self.estimation_window.results_list.currentItem()
        result = self.results.get(item.data(QtCore.Qt.UserRole)) if item else None
        if result is None: return

        self.bpm_field.setValue(float(result.rounded_bpm))
        self.offset_field.setValue(result.grid_offset % (60 / self.bpm))
        self.redraw()

    def on_finished(self):
        self.estimation_window.estimate_button.setEnabled(True)
        self.open_file_action.setEnabled(True)
        self.recent_menu.setEnabled(True)

    def first_beat(self):
        return -self.offset

    def move_first_beat(self, beats):
        self.offset -= beats * 60 / self.bpm
        self.redraw()

    def on_bpm(self, value):
        self.bpm = value
        self.redraw()

    def on_offset(self, value):
        self.offset = value
        self.redraw()
    
    def on_scrollbar(self, value):
        self.playback_pos = value
        self.playhead.setValue(self.current_time())
        self.follow()

    def redraw(self):
        self.offset_field.blockSignals(True)
        self.offset_field.setValue(self.offset)
        self.offset_field.blockSignals(False)
        self.draw_grid()

    def draw_grid(self):
        if self.audio is None: return

        t = np.arange(self.first_beat(), len(self.audio.samples) / self.audio.srate, 60 / self.bpm)
        self.beat_times = t

        is_measure = np.arange(len(t)) % 4 == 0
        for curve, times in ((self.measures, t[is_measure]), (self.grid, t[~is_measure])):
            curve.setData(np.tile([-1.1, 1.1], len(times)), np.repeat(times, 2), connect="pairs")
        self.draw_labels()

        self.lead = max(int(-self.first_beat() * self.audio.srate), 0)
        times = np.maximum(t + self.lead / self.audio.srate, 0)
        length = len(self.audio.samples) + self.lead

        self.clicks = (librosa.clicks(times=times[times >= 0], sr=self.audio.srate, length=length, click_freq=1500, click_duration=0.02) if len(times) else np.zeros(length))

    def draw_labels(self):
        if self.audio is None or not len(self.beat_times): return

        top, bottom = self.plot.viewRange()[1]
        self.grid.setVisible((bottom - top) * self.bpm / 60 <= 18)

        downbeats = self.beat_times[::4]
        visible = np.flatnonzero((downbeats >= top) & (downbeats <= bottom))
        
        while len(self.labels) < len(visible):
            label = pg.TextItem(color="w", anchor=(1, 0.5))
            self.plot.addItem(label, ignoreBounds=True)
            self.labels.append(label)

        for i, label in enumerate(self.labels):
            label.setVisible(i < len(visible))
            if i < len(visible):
                label.setText(str(visible[i]))
                label.setPos(-1.15, downbeats[visible[i]])

    def update_hud(self):
        self.hud.setText(
            f'<span style="color: #505050;">BPM: </span>'
            f'<span style="color: #ffffff;">{self.bpm} </span>'
            f'<span style="color: #505050;">Measure: </span>'
            f'<span style="color: #ffffff;">{float((self.current_time() + self.offset) * self.bpm / 240):.2f} </span>'
            f'<span style="color: #505050;">Time: </span>'
            f'<span style="color: #ffffff;">{self.format_time(self.current_time())}</span>')

    def format_time(self, seconds):
        sign = "-" if seconds < 0 else ""
        ms = round(abs(seconds) * 1000)
        minutes, ms = divmod(ms, 60000)
        secs, ms = divmod(ms, 1000)
        return f"{sign}{minutes:02d}:{secs:02d}.{ms:03d}"
    
    #TODO Interesting
    def build_wave(self, size):
        for item in self.tiles:
            self.plot.removeItem(item)
        self.tiles = []
        self.tile_size = size

        samples = self.audio.samples
        edges = np.arange(0, len(samples), size)
        counts = np.diff(np.append(edges, len(samples)))
        # reduceat applies maximum and add to each slice of edges, where edges is when each bin starts
        # we divide by loudest to normalize 
        peak = np.maximum.reduceat(np.abs(samples), edges) / self.loudest
        rms = np.sqrt(np.add.reduceat(samples ** 2, edges) / counts) / self.loudest
        t = (edges + counts / 2) / self.audio.srate
        
        for widths, shade, z in ((peak, 0.45, -2), (rms, 0.85, -1)):
            colour = pg.colormap.get("magma").map(shade, mode="qcolor")
            for i in range(0, len(t), 1000):
                w, y = widths[i:i + 1001], t[i:i + 1001]
                item = self.wave_item(colour)
                item.setPath(pg.arrayToQPath(np.concatenate([w, -w[::-1]]).astype(float), np.concatenate([y, y[::-1]])))

                item.setZValue(z)
                self.plot.addItem(item, ignoreBounds=True)
                self.tiles.append(item)

    def wave_item(self, colour):
        item = QtWidgets.QGraphicsPathItem()
        item.setBrush(pg.mkBrush(colour))
        item.setPen(pg.mkPen(None))
        return item
    
    def draw_wave(self, *_):
        if self.audio is None: return
        view = self.plot.getViewBox()
        top, bottom = view.viewRange()[1]
        pixels = max(int(view.height() * self.devicePixelRatioF()), 100)
        # bundle up the samples found in a pixel into bins to be drawn
        # example: 10s visible, 44100 hz and 1000 pixels, 441000 samples / 100 so 441 samples per bin
        size = max(round((bottom - top) * self.audio.srate / pixels), 1)
        if not self.tile_size or abs(size - self.tile_size) > self.tile_size * 0.01: self.build_wave(size)

        self.draw_labels()

    #TODO Interesting
    def callback(self, out, frames, time_info, status):
        # gives sound device data to play, and stops it once playback pos is farther than len(samples)
        pos = self.playback_pos
        music = self.window_of(self.audio.samples, pos, frames)
        mix = (self.music_volume / self.loudest * music).astype(np.float32)
        samples = self.audio.samples

        if self.click_on:
            mix += self.click_volume * self.window_of(self.clicks, pos + self.lead, frames)
    
        out[:, 0] = np.clip(mix, -1, 1)
        self.playback_pos += frames
        if self.playback_pos >= len(samples): raise sd.CallbackStop

    def window_of(self, data, start, frames):
        # returns array of frame samples
        # if start or end of audio will pad with 0 to fill frame
        result = np.zeros(frames, dtype=np.float32)

        skip = min(max(-start, 0), frames)
        part = data[max(start, 0):max(start + frames, 0)]

        result[skip:skip + len(part)] = part
        return result
    
    def play_toggle(self):
        if not self.stream: return
        if self.stream.active: self.stream.stop()
        else:
            self.stream.stop()
            if self.playback_pos >= len(self.audio.samples): self.playback_pos = 0
            self.stream.start()

    def go_to_sample(self, event):
        if self.audio is not None and event.button() == QtCore.Qt.LeftButton:
            y = self.plot.getViewBox().mapSceneToView(event.scenePos()).y()
            self.playback_pos = int(np.clip(y * self.audio.srate, -self.lead, len(self.audio.samples) - 1))

    def current_time(self):
        lag = self.stream.latency if self.stream.active else 0
        return self.playback_pos / self.audio.srate - lag
    
    def follow(self, span=None):
        if span is None:
            top, bottom = self.plot.viewRange()[1]
            span = bottom - top
        span = float(np.clip(span, 0.25 * 240 / self.bpm, 12 * 240 / self.bpm))
        start = self.current_time() - 0.2 * span
        pixel = span / max(self.plot.getViewBox().height() * self.devicePixelRatioF(), 100)

        self.scrollbar.blockSignals(True)
        self.scrollbar.setRange(-self.lead, len(self.audio.samples) - 1)
        self.scrollbar.setPageStep(round(span * self.audio.srate))
        self.scrollbar.setValue(self.playback_pos)
        self.scrollbar.blockSignals(False)

        start = round(start / pixel) * pixel
        self.plot.setYRange(start, start + span, padding=0)

    def move_playhead(self):
        if self.audio is None: return
        self.playhead.setValue(self.current_time())
        self.update_hud()
        self.follow()

    def on_wheel(self, notches, zoom):
        if self.audio is None: return
        top, bottom = self.plot.viewRange()[1]
        span = bottom - top
        if zoom:
            span /= 1.2 ** notches
        else:
            step = int(notches * 0.1 * span * self.audio.srate)
            self.playback_pos = int(np.clip(self.playback_pos - step, -self.lead, len(self.audio.samples) - 1))
        self.follow(span)
        self.playhead.setValue(self.current_time())

    def closeEvent(self, event):
        if self.stream:
            self.stream.close()
        if self.worker:
            self.worker.wait()
        super().closeEvent(event)

def run():
    pg.setConfigOptions(imageAxisOrder="row-major")
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
    window = Window()
    window.resize(750, 800)
    window.show()
    return app.exec()
