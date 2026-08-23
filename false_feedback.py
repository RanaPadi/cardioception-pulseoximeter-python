import argparse
from psychopy import visual, core, event
import threading, os, csv
from datetime import datetime
from cardioception.HBC.parameters import getParameters

parser = argparse.ArgumentParser()
parser.add_argument('--threshold', type=float, default=5.0,
                    help='BPM difference for negative feedback')
args = parser.parse_args()
THRESHOLD_BPM = args.threshold

SHOW_BPM          = True
LOG_CSV           = True
REFRACTORY_PERIOD = 0.5
MAX_DURATION      = 95.0

def run_fade_animation(win, timer, fade_duration,
                       reference_circle, feedback_circle,
                       bpm_text, overall_start, display_bpm):
    start = timer.getTime()
    while timer.getTime() - start < fade_duration:
        keys = event.getKeys()
        if 'escape' in keys:
            event.clearEvents()
            raise KeyboardInterrupt()
        event.clearEvents()

        elapsed = timer.getTime() - overall_start
        if bpm_text:
            bpm_text.text = f"Time: {elapsed:.1f} s\nBPM: {int(display_bpm)}"
        reference_circle.draw()
        feedback_circle.opacity = (timer.getTime() - start) / fade_duration
        feedback_circle.draw()
        if bpm_text:
            bpm_text.draw()
        win.flip()

def compute_avg_ibi(beats, t0, t1):
    ibis = []
    for prev, curr in zip(beats, beats[1:]):
        if t0 <= prev < curr <= t1:
            ibi = curr - prev
            if ibi >= REFRACTORY_PERIOD:
                ibis.append(ibi)
    return (sum(ibis)/len(ibis)) if ibis else None

def false_feedback():
    params = getParameters(participant="Participant_",
                           session="001",
                           setup="behavioral",
                           serialPort="COM3")
    win = params['win']
    win.color = [-0.5, -0.5, -0.5]
    reference_circle = visual.Circle(win, radius=0.4, edges=100,
                                     fillColor=None, lineColor='white',
                                     opacity=0.3)
    feedback_circle = visual.Circle(win, radius=0.4, edges=100,
                                    fillColor='green', lineColor=None,
                                    opacity=0.0)
    bpm_text = (visual.TextStim(win, text='', pos=(0,0), units='pix',
                                height=32, color='white', font='Arial',
                                alignText='centre')
                if SHOW_BPM else None)

    params['oxiTask'].setup()
    timer = core.Clock()
    overall_start = timer.getTime()

    beats = []
    stop_event = threading.Event()
    def collect_beats():
        while not stop_event.is_set():
            params['oxiTask'].waitBeat()
            beats.append(timer.getTime())
    thread = threading.Thread(target=collect_beats, daemon=True)
    thread.start()

    if LOG_CSV:
        os.makedirs('BPM_Logs', exist_ok=True)
        ts = datetime.now().strftime('%Y%m%d_%H%M%S')
        path = f'BPM_Logs/false_bpm_log_{ts}.csv'
        with open(path, 'w', newline='') as log_file:
            csv_writer = csv.writer(log_file)
            csv_writer.writerow(['Phase','Time (s)','Measured BPM','False BPM','Note'])

            try:
                while timer.getTime() - overall_start < 5:
                    keys = event.getKeys()
                    if 'escape' in keys:
                        event.clearEvents()
                        raise KeyboardInterrupt()
                    event.clearEvents()

                    reference_circle.draw()
                    if bpm_text:
                        elapsed = timer.getTime() - overall_start
                        bpm_text.text = f"Measuring…\nTime: {elapsed:.1f} s"
                        bpm_text.draw()
                    win.flip()
                    core.wait(0.01)

                t0 = overall_start
                t1 = overall_start + 5
                avg_ibi = compute_avg_ibi(beats, t0, t1) or 1.0
                measured_bpm = 60 / avg_ibi
                neg_bpm = max(measured_bpm - THRESHOLD_BPM, 1.0)
                neg_interval = 60 / neg_bpm
                csv_writer.writerow([
                    'Initial',
                    f'{t1 - overall_start:.3f}',
                    f'{measured_bpm:.1f}',
                    f'{neg_bpm:.1f}',
                    f'Threshold {THRESHOLD_BPM}'
                ])

                phase_start = overall_start + 5
                next_pulse = phase_start + neg_interval

                for cycle in range(6):
                    block_start = phase_start
                    block_end = block_start + 15
                    meas_start = block_start + 10
                    meas_end = block_end

                    while (timer.getTime() < block_end and
                           timer.getTime() - overall_start < MAX_DURATION):
                        keys = event.getKeys()
                        if 'escape' in keys:
                            event.clearEvents()
                            raise KeyboardInterrupt()
                        event.clearEvents()

                        now = timer.getTime()
                        if now >= next_pulse:
                            csv_writer.writerow([
                                'Animation',
                                f'{now - overall_start:.3f}',
                                f'{measured_bpm:.1f}',
                                f'{neg_bpm:.1f}',
                                'Onset'
                            ])
                            run_fade_animation(win, timer, fade_duration=0.2,
                                               reference_circle=reference_circle,
                                               feedback_circle=feedback_circle,
                                               bpm_text=bpm_text,
                                               overall_start=overall_start,
                                               display_bpm=neg_bpm)
                            next_pulse += neg_interval
                        else:
                            reference_circle.draw()
                            if bpm_text:
                                elapsed = now - overall_start
                                bpm_text.text = (f"Time: {elapsed:.1f} s\n"
                                                 f"BPM: {int(neg_bpm)}")
                                bpm_text.draw()
                            win.flip()
                            core.wait(0.01)

                    if timer.getTime() - overall_start >= MAX_DURATION:
                        break

                    avg = compute_avg_ibi(beats, meas_start, meas_end) or avg_ibi
                    measured_bpm = 60 / avg
                    neg_bpm = max(measured_bpm - THRESHOLD_BPM, 1.0)
                    neg_interval = 60 / neg_bpm
                    csv_writer.writerow([
                        'Update',
                        f'{meas_end - overall_start:.3f}',
                        f'{measured_bpm:.1f}',
                        f'{neg_bpm:.1f}',
                        'Threshold applied'
                    ])

                    next_pulse = meas_end + neg_interval
                    phase_start = block_end

                visual.TextStim(win, text='End of False Feedback',
                                height=0.1, color='white').draw()
                win.flip()
                core.wait(3)

            except KeyboardInterrupt:
                visual.TextStim(win, text='Experiment terminated.',
                                height=0.1, color='white').draw()
                win.flip()
                core.wait(2)

            finally:
                stop_event.set()
                thread.join(timeout=0)
                win.close()
                core.quit()

if __name__ == '__main__':
    false_feedback()
