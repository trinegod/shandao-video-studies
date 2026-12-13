"""Numerical checks of the supplied mix and optional encoded film; not a listening review."""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / 'Shandao-Complete'
FFMPEG = ROOT / '.tools/bin/ffmpeg'
RATE = 48000
SAMPLES = 84 * RATE


def pcm(arguments):
    data = subprocess.check_output([
        str(FFMPEG), '-v', 'error', '-nostdin', *arguments,
        '-t', '84', '-ar', str(RATE), '-ac', '2', '-c:a', 'pcm_f32le', '-f', 'f32le', '-'
    ])
    audio = np.frombuffer(data, dtype='<f4').reshape(-1, 2)
    if len(audio) != SAMPLES or not np.isfinite(audio).all():
        raise ValueError(f'Unexpected sample count or nonfinite audio: {len(audio)}')
    return audio


def measure(audio):
    differences = np.abs(np.diff(audio, axis=0))
    seam = np.abs(audio[0] - audio[-1])
    seconds = audio.reshape(84, RATE, 2)
    rms = np.sqrt(np.mean(seconds.astype(np.float64) ** 2, axis=(1, 2)))
    return {
        'samples_per_channel': len(audio), 'sample_rate': RATE, 'channels': 2,
        'peak_absolute': float(np.max(np.abs(audio))),
        'samples_at_or_above_full_scale': int(np.count_nonzero(np.abs(audio) >= 1)),
        'rms_by_second': rms.tolist(),
        'entirely_silent_seconds': np.flatnonzero(np.max(np.abs(seconds), axis=(1, 2)) == 0).tolist(),
        'wrap_boundary_step_per_channel': seam.tolist(),
        'adjacent_sample_step_percentile_99_9': float(np.percentile(differences, 99.9)),
        'maximum_adjacent_sample_step': float(differences.max()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--film', type=Path)
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    mix = (
        '[2:a]atrim=duration=12,asetpts=PTS-STARTPTS[a1];'
        '[0:a]atrim=duration=49,asetpts=PTS-STARTPTS,volume=1.18,adelay=11000|11000[a2];'
        '[1:a]asplit=2[end][tail];'
        '[end]atrim=duration=25,asetpts=PTS-STARTPTS,adelay=59000|59000[a3];'
        '[tail]atrim=start=25:duration=1,asetpts=PTS-STARTPTS[a4];'
        '[a1][a2][a3][a4]amix=inputs=4:duration=longest:normalize=0,atrim=duration=84[a]'
    )
    expected = pcm([
        '-i', str(KIT / 'film/bridge.m4a'), '-i', str(KIT / 'film/summit.m4a'),
        '-i', str(KIT / 'Shandao-Village-V3.mp4'), '-filter_complex_threads', '3',
        '-filter_complex', mix, '-map', '[a]'
    ])
    report = {'review_type': 'numerical; no auditory perception claimed', 'supplied_mix': measure(expected)}
    if args.film:
        actual = pcm(['-i', str(args.film), '-map', '0:a:0'])
        error = actual.astype(np.float64) - expected
        signal = np.mean(expected.astype(np.float64) ** 2)
        noise = np.mean(error ** 2)
        report.update({'film': str(args.film), 'encoded_film': measure(actual),
                       'encoded_mix_rmse': float(np.sqrt(noise)),
                       'encoded_mix_signal_to_error_db': float(10 * np.log10(signal / noise))})
    args.report.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({key: {k: v for k, v in value.items() if k != 'rms_by_second'}
                      if isinstance(value, dict) else value for key, value in report.items()}, indent=2))


if __name__ == '__main__':
    main()
