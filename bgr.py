import os
os.environ["TORCHAUDIO_BACKEND"] = "soundfile"

import subprocess
import sys
import shutil

def ensure_python_310():
    try:
        r = subprocess.run(
            ["py", "-3.10", "--version"],
            capture_output=True,
            text=True,
            check=True
        )
        print(f"Using {r.stdout.strip()}")
    except Exception:
        print("❌ Python 3.10 not found. Install with:")
        print("   winget install Python.Python.3.10")
        sys.exit(1)

def separate_audio(input_file):
    input_file = os.path.abspath(input_file)
    workdir = os.path.dirname(input_file)
    base = os.path.splitext(os.path.basename(input_file))[0]

    cmd = [
        "py", "-3.10",
        "-m", "demucs",
        "-n", "htdemucs",
        "--two-stems=vocals",
        "--out", workdir,
        input_file
    ]

    print("\n▶ Running Demucs with Python 3.10...\n")
    subprocess.run(cmd, check=True)

    # Correct Demucs 4.x output path
    demucs_dir = os.path.join(workdir, "htdemucs", base)

    vocal_src = os.path.join(demucs_dir, "vocals.wav")
    music_src = os.path.join(demucs_dir, "instrumental.wav")

    if not os.path.isfile(vocal_src) or not os.path.isfile(music_src):
        raise RuntimeError(f"Expected files not found in {demucs_dir}")

    vocal_out = os.path.join(workdir, f"{base}_vocal.wav")
    music_out = os.path.join(workdir, f"{base}_music.wav")

    shutil.move(vocal_src, vocal_out)
    shutil.move(music_src, music_out)

    # Cleanup
    shutil.rmtree(os.path.join(workdir, "htdemucs"), ignore_errors=True)

    print("\n✅ DONE SUCCESSFULLY")
    print(f"🎤 Vocal : {vocal_out}")
    print(f"🎵 Music : {music_out}")

def main():
    print("=== AI Vocal Remover (Python 3.10 enforced) ===")
    ensure_python_310()

    if len(sys.argv) != 2:
        print("Usage: python a.py <audio_file>")
        sys.exit(1)

    try:
        separate_audio(sys.argv[1])
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    main()
