"""Testes unitários para o módulo de análise ergonômica e máquina de estados."""

import pytest
import numpy as np
from core.math_model import Point3D
from vision.pose_detector import Keypoints, PoseDetector
from analysis.posture_analyzer import PostureAnalyzer, PostureState


def create_mock_keypoints(neck_dx: float = 0.0, shoulder_dy: float = 0.0) -> Keypoints:
    """Cria um conjunto sintético de keypoints para testes determinísticos."""
    # Ombros centrados em y=0.6, nariz em x=0.5+neck_dx, y=0.3
    left_sh = Point3D(0.4, 0.6, 0.0)
    right_sh = Point3D(0.6, 0.6 + shoulder_dy, 0.0)
    nose = Point3D(0.5 + neck_dx, 0.3, 0.0)
    left_ear = Point3D(0.45, 0.28, 0.0)
    right_ear = Point3D(0.55, 0.28, 0.0)
    return Keypoints(
        nose=nose,
        left_ear=left_ear,
        right_ear=right_ear,
        left_shoulder=left_sh,
        right_shoulder=right_sh,
    )


def test_no_person_detected():
    analyzer = PostureAnalyzer()
    metrics = analyzer.analyze(None)
    assert metrics.state == PostureState.NO_PERSON
    assert metrics.status_message == "Nenhuma pessoa detectada na câmera"


def test_good_posture_flow():
    analyzer = PostureAnalyzer(max_neck_angle_deg=15.0)
    kp = create_mock_keypoints(neck_dx=0.0)

    # Executa múltiplos frames simulados em postura perfeita
    for _ in range(5):
        metrics = analyzer.analyze(kp, current_time=1.0)

    assert metrics.state == PostureState.GOOD
    assert metrics.delta_neck < 5.0
    assert len(metrics.violations) == 0
    assert metrics.bad_posture_duration == 0.0


def test_calibration_routine():
    analyzer = PostureAnalyzer()
    analyzer.start_calibration(num_samples=10)
    assert not analyzer.is_calibrated

    kp = create_mock_keypoints(neck_dx=0.0)
    for i in range(10):
        metrics = analyzer.analyze(kp, current_time=float(i))
        if i < 9:
            assert metrics.state == PostureState.CALIBRATING

    assert analyzer.is_calibrated
    assert metrics.is_calibrated


def test_tolerance_timer_and_bad_posture_transition():
    # Tolerância de 5 segundos para o teste automatizado
    analyzer = PostureAnalyzer(max_neck_angle_deg=10.0, tolerance_seconds=5.0)
    analyzer.baseline_neck = 0.0
    analyzer.is_calibrated = True

    # Posição com cabeça muito inclinada para o lado
    bad_kp = create_mock_keypoints(neck_dx=0.2)

    # 1. Primeiro segundo de má postura -> deve ficar em WARNING (tolerância)
    t = 100.0
    metrics = analyzer.analyze(bad_kp, current_time=t)
    for _ in range(5):
        t += 0.2
        metrics = analyzer.analyze(bad_kp, current_time=t)

    assert metrics.state == PostureState.WARNING
    assert metrics.bad_posture_duration > 0.0
    assert metrics.bad_posture_duration < 5.0
    assert len(metrics.violations) > 0

    # 2. Após 5.5 segundos contínuos de má postura -> transita para BAD
    for _ in range(30):
        t += 0.2
        metrics = analyzer.analyze(bad_kp, current_time=t)

    assert metrics.state == PostureState.BAD
    assert metrics.bad_posture_duration >= 5.0
    assert metrics.tolerance_progress == 1.0

    # 3. Postura corrigida -> timer deve decair e retornar para GOOD
    good_kp = create_mock_keypoints(neck_dx=0.0)
    for _ in range(50):
        t += 0.2
        metrics = analyzer.analyze(good_kp, current_time=t)

    assert metrics.state == PostureState.GOOD
    assert metrics.bad_posture_duration == 0.0


def test_pose_detector_init_and_blank_frame():
    detector = PoseDetector()
    blank = np.zeros((480, 640, 3), dtype=np.uint8)
    res = detector.detect(blank)
    assert res.detected is False
    assert res.keypoints is None

    # Desenho em frame vazio não deve gerar erro
    annotated = detector.draw_skeleton_overlay(blank, res)
    assert annotated.shape == (480, 640, 3)
    detector.close()


def create_frontal_webcam_keypoints(
    neck_dx: float = 0.0,
    shoulder_angle_deg: float = 0.0,
    ear_angle_deg: float = 0.0,
) -> Keypoints:
    """Cria keypoints realistas de webcam frontal (lado esquerdo anatômico com x maior)."""
    import math

    sh_dx = 0.4
    sh_dy = sh_dx * math.tan(math.radians(shoulder_angle_deg))
    ear_dx = 0.16
    ear_dy = ear_dx * math.tan(math.radians(ear_angle_deg))

    # Em câmera frontal: ombro esquerdo (p11) está à direita da imagem (x=0.7)
    left_sh = Point3D(0.7, 0.6 + sh_dy / 2.0, 0.0)
    right_sh = Point3D(0.3, 0.6 - sh_dy / 2.0, 0.0)
    nose = Point3D(0.5 + neck_dx, 0.3, 0.0)
    left_ear = Point3D(0.58, 0.28 + ear_dy / 2.0, 0.0)
    right_ear = Point3D(0.42, 0.28 - ear_dy / 2.0, 0.0)
    return Keypoints(
        nose=nose,
        left_ear=left_ear,
        right_ear=right_ear,
        left_shoulder=left_sh,
        right_shoulder=right_sh,
    )


def test_frontal_webcam_good_posture_and_ema_continuity():
    """Valida que câmera frontal com ombros em ~2.4° fica GOOD e sem salto EMA ao cruzar 0°."""
    analyzer = PostureAnalyzer(
        max_neck_angle_deg=15.0,
        max_shoulder_angle_deg=8.0,
        max_head_tilt_deg=10.0,
        tolerance_seconds=30.0,
    )

    # 1. Antes da calibração: ombros levemente inclinados em 2.4° devem ser GOOD (não 177.6°)
    t = 1.0
    for angle in [2.4, 2.0, 1.0, 0.0, -1.0, -2.0, -2.4, -1.0, 0.0, 2.4]:
        kp = create_frontal_webcam_keypoints(shoulder_angle_deg=angle, ear_angle_deg=angle)
        metrics = analyzer.analyze(kp, current_time=t)
        t += 0.033
        assert metrics.state == PostureState.GOOD
        assert abs(metrics.shoulder_angle_smoothed) < 3.0
        assert metrics.delta_shoulder < 3.0
        assert abs(metrics.head_tilt_smoothed) < 3.0
        assert len(metrics.violations) == 0

    # 2. Calibração em postura neutra frontal
    analyzer.start_calibration(num_samples=10)
    neutral_kp = create_frontal_webcam_keypoints(shoulder_angle_deg=1.0, ear_angle_deg=0.5)
    for _ in range(10):
        metrics = analyzer.analyze(neutral_kp, current_time=t)
        t += 0.033
    assert analyzer.is_calibrated
    assert abs(analyzer.baseline_shoulder) < 3.0

    # 3. Inclinação real acentuada dos ombros (14°) deve disparar WARNING
    tilted_kp = create_frontal_webcam_keypoints(shoulder_angle_deg=14.0)
    for _ in range(15):
        metrics = analyzer.analyze(tilted_kp, current_time=t)
        t += 0.1
    assert metrics.state == PostureState.WARNING
    assert any("ombros" in v.lower() for v in metrics.violations)

    # 4. Retorno à postura nivelada volta para GOOD
    for _ in range(25):
        metrics = analyzer.analyze(neutral_kp, current_time=t)
        t += 0.1
    assert metrics.state == PostureState.GOOD


def test_resolve_model_path_pyinstaller_meipass(tmp_path, monkeypatch):
    """Valida resolução do arquivo .task dentro de um bundle congelado (sys._MEIPASS)."""
    from vision.pose_detector import DEFAULT_MODEL_FILENAME, resolve_default_model_path

    fake_bundle_dir = tmp_path / "meipass_bundle"
    fake_bundle_dir.mkdir()
    fake_model = fake_bundle_dir / DEFAULT_MODEL_FILENAME
    fake_model.write_bytes(b"fake-task-weights")

    monkeypatch.setattr("sys._MEIPASS", str(fake_bundle_dir), raising=False)
    monkeypatch.setattr("sys.frozen", True, raising=False)

    resolved = resolve_default_model_path()
    assert resolved == str(fake_model)


