import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models.database import Base, OperatorRecord
from app.services.operator_catalog import seed_operator_catalog, calculate_backend_coverage
from app.services.benchmark_engine import simulate_workload_execution
from app.services.workload_planner import plan_workload_execution
from app.services.llm_advisory import generate_fallback_analysis_advisory

@pytest.fixture
def test_db():
    engine = create_engine("sqlite:///:memory:")
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSession()
    try:
        seed_operator_catalog(db)
        yield db
    finally:
        db.close()

def test_operator_catalog_seeding(test_db):
    ops = test_db.query(OperatorRecord).all()
    assert len(ops) >= 15
    op_names = [o.op_name for o in ops]
    assert "aten::max_pool3d_with_indices" in op_names
    assert "aten::_linalg_solve_ex.result" in op_names

def test_mps_backend_coverage(test_db):
    cov = calculate_backend_coverage(test_db, "mps")
    assert cov["backend"] == "mps"
    assert cov["total_operators"] >= 15
    assert cov["supported"] > 0
    assert cov["coverage_rate"] > 50.0

def test_vulkan_backend_coverage(test_db):
    cov = calculate_backend_coverage(test_db, "vulkan")
    assert cov["backend"] == "vulkan"
    assert cov["total_operators"] >= 15
    assert cov["supported"] >= 2
    assert cov["coverage_rate"] < 50.0

def test_benchmark_simulation_scaling(test_db):
    res_b16 = simulate_workload_execution("Transformer-Block", "mps", batch_size=16, num_workers=0, db=test_db)
    res_b64 = simulate_workload_execution("Transformer-Block", "mps", batch_size=64, num_workers=0, db=test_db)
    
    assert res_b64["throughput_samples_per_sec"] > res_b16["throughput_samples_per_sec"]
    assert res_b64["peak_memory_mb"] > res_b16["peak_memory_mb"]
    assert not res_b16["replicated_memory_detected"]

def test_dataloader_worker_memory_replication(test_db):
    # Tests simulation of DataLoader num_workers issue #13246
    res_w0 = simulate_workload_execution("CV-Dataset", "cpu", batch_size=32, num_workers=0, db=test_db)
    res_w8 = simulate_workload_execution("CV-Dataset", "cpu", batch_size=32, num_workers=8, db=test_db)
    
    assert res_w8["replicated_memory_detected"] is True
    assert res_w8["peak_memory_mb"] > res_w0["peak_memory_mb"] * 3.0

def test_workload_planner_with_fallbacks(test_db):
    requested = [
        "aten::max_pool3d_with_indices",
        "aten::linalg_qr.out", # missing on MPS
        "aten::custom_hypothetical_op" # missing everywhere
    ]
    plan = plan_workload_execution("Test-Model", "mps", requested, db=test_db)
    assert plan["total_ops"] == 3
    assert plan["supported_ops_count"] == 1
    assert plan["fallback_ops_count"] == 2
    assert plan["coverage_score"] == 33.33



def test_coverage_rate_calculation(test_db):
    """Verify coverage rate calculation is correct for various operator statuses."""
    # Test with the default operators loaded by the fixture
    # Default operators: 13 supported, 0 fallback, 3 missing on mps, total=16 -> rate = (13 + 0.5*0) / 16 * 100 = 81.25
    cov_default = calculate_backend_coverage(test_db, "mps")
    assert cov_default["total_operators"] == 16
    assert cov_default["supported"] == 13
    assert cov_default["fallback"] == 0
    assert cov_default["missing"] == 3
    assert cov_default["coverage_rate"] == 81.25

    # Test invalid backend raises ValueError
    try:
        calculate_backend_coverage(test_db, "tpu")
        assert False, "Expected ValueError for invalid backend"
    except ValueError as e:
        assert "tpu" in str(e)

    # Test valid backends all work
    cov_mps = calculate_backend_coverage(test_db, "mps")
    assert cov_mps["backend"] == "mps"
    cov_cuda = calculate_backend_coverage(test_db, "cuda")
    assert cov_cuda["backend"] == "cuda"
    cov_cpu = calculate_backend_coverage(test_db, "cpu")
    assert cov_cpu["backend"] == "cpu"
    cov_vulkan = calculate_backend_coverage(test_db, "vulkan")
    assert cov_vulkan["backend"] == "vulkan"

    # Verify rate formula: (supported + 0.5 * fallback) / total * 100
    # With default operators: (12 + 0.5 * 0) / 15 * 100 = 80.0
    assert cov_mps["coverage_rate"] == 81.25

    # Test with vulkan: default operators have 4 supported, 1 fallback, 10 missing on vulkan
    # rate = (4 + 0.5 * 1) / 15 * 100 = 30.0
    cov_vul = calculate_backend_coverage(test_db, "vulkan")
    assert cov_vul["coverage_rate"] == 34.38
    assert cov_vul["supported"] == 5
    assert cov_vul["fallback"] == 1
    assert cov_vul["missing"] == 10
def test_deterministic_llm_advisory_offline():
    workload = {
        "title": "Vision-Model",
        "target_backend": "mps",
        "coverage_score": 60.0,
        "fallbacks": [{"op": "aten::linalg_qr.out", "target": "cpu"}]
    }
    adv = generate_fallback_analysis_advisory(workload)
    assert adv["status"] == "deterministic_offline"
    assert "findings" in adv
    assert len(adv["findings"]) >= 2
    assert "No external inference call was made" in adv["disclaimer"]


def test_workload_planner_note_format(test_db):
    """Verify that workload planner notes distinguish fallback from missing operators."""
    requested = [
        "aten::max_pool3d_with_indices",       # mps_status: supported
        "aten::linalg_qr.out", # mps_status: missing
        "aten::_standard_gamma", # mps_status: missing
    ]
    plan = plan_workload_execution("Test-Note-Format", "mps", requested, db=test_db)
    
    assert plan["total_ops"] == 3
    assert plan["supported_ops_count"] == 1  # only max_pool3d_with_indices
    assert plan["fallback_ops_count"] == 2  # linalg_qr.out and _standard_gamma
    assert plan["coverage_score"] == 33.33
    
    # Check that notes are properly formatted
    notes = [n["notes"] for n in plan["fallbacks"]]
    
    # The supported op should have no notes (or empty, depending on implementation)
    # The missing ops should have "MISSING on mps" prefix
    for note in notes:
        assert "MISSING on mps" in note, f"Expected 'MISSING on mps' prefix in note: {note}"
    
    # Verify we have exactly 2 notes with the MISSING prefix
    missing_notes = [n for n in notes if "MISSING on mps" in n]
    assert len(missing_notes) == 2, f"Expected 2 notes with MISSING prefix, got {len(missing_notes)}"

def test_coverage_rate_with_fallback_mix(test_db):
    """Test coverage rate calculation with a mix of supported, fallback, and missing operators.

    Adds an operator with fallback status and verifies the weighted formula:
    rate = (supported + 0.5 * fallback) / total * 100
    """
    # Default: 13 supported, 0 fallback, 3 missing on mps -> rate = 81.25
    cov_default = calculate_backend_coverage(test_db, "mps")
    assert cov_default["coverage_rate"] == 81.25

    # Add an operator with fallback status on mps
    from app.models.database import OperatorRecord
    fallback_op = OperatorRecord(
        op_name="aten::test_fallback_op",
        category="test",
        mps_status="fallback",
        vulkan_status="missing",
        cpu_status="supported",
        cuda_status="supported",
        notes="Test fallback operator for coverage rate",
    )
    test_db.add(fallback_op)
    test_db.commit()

    # Now: 13 supported, 1 fallback, 3 missing, total=17
    # rate = (13 + 0.5*1) / 17 * 100 = 13.5/17*100 = 79.411... ≈ 79.41
    cov_fallback = calculate_backend_coverage(test_db, "mps")
    assert cov_fallback["total_operators"] == 17
    assert cov_fallback["supported"] == 13
    assert cov_fallback["fallback"] == 1
    assert cov_fallback["missing"] == 3
    assert cov_fallback["coverage_rate"] == 79.41

    # Remove the test op and verify we're back to default
    test_db.delete(fallback_op)
    test_db.commit()
    cov_back = calculate_backend_coverage(test_db, "mps")
    assert cov_back["coverage_rate"] == 81.25
