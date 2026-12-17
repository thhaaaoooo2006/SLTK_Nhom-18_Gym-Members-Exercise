"""
Chương 4.3 (Mục C): Xác định biến độc lập và So sánh mô hình hồi quy tuyến tính bội.

Quy trình thực hiện:
1. Giữ Session_Duration (hours) làm x1.
2. Lập danh sách 9 biến định lượng ứng viên còn lại (loại BMI do phụ thuộc Weight & Height).
3. Tính tương quan từng biến với Y (Calories_Burned), với x1, và với phần dư hồi quy đơn.
4. Ước lượng OLS (tự cài đặt bằng NumPy) và so sánh mô hình 10 biến, 8 biến và 3 biến
   (Session_Duration, Avg_BPM, Age).
5. Xuất bảng so sánh ra outputs/tables/08_model_comparison.csv.
"""

from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "raw" / "gym_members_exercise_tracking.csv"
TABLES_DIR = ROOT / "outputs" / "tables"
TABLES_DIR.mkdir(parents=True, exist_ok=True)


def fit_ols(X: np.ndarray, y: np.ndarray) -> dict:
    """Ước lượng bình phương nhỏ nhất (OLS) cho mô hình tuyến tính bội có hệ số chặn."""
    n, k = X.shape
    X_design = np.column_stack([np.ones(n), X])
    beta_hat = np.linalg.solve(X_design.T @ X_design, X_design.T @ y)
    y_hat = X_design @ beta_hat
    residuals = y - y_hat

    sse = float(np.sum(residuals ** 2))
    sst = float(np.sum((y - np.mean(y)) ** 2))
    ssr = sst - sse
    r2 = 1.0 - sse / sst
    adj_r2 = 1.0 - (sse / (n - k - 1)) / (sst / (n - 1))
    s = float(np.sqrt(sse / (n - k - 1)))

    return {
        "n": n,
        "k": k,
        "beta_hat": beta_hat,
        "y_hat": y_hat,
        "residuals": residuals,
        "SSR": ssr,
        "SSE": sse,
        "SST": sst,
        "R2": r2,
        "Adj_R2": adj_r2,
        "s": s,
    }


def main() -> None:
    df = pd.read_csv(DATA_PATH)
    y_col = "Calories_Burned"
    x1_col = "Session_Duration (hours)"

    # Danh sách biến cho 3 mô hình cần so sánh (Mục C.4)
    # TODO: Tinh chỉnh đúng tên cột 10 biến & 8 biến sau khi chốt loại 2 biến
    model_specs = {
        "Model_10_vars": [
            "Session_Duration (hours)",
            "Avg_BPM",
            "Age",
            "Max_BPM",
            "Resting_BPM",
            "Weight (kg)",
            "Height (m)",
            "Fat_Percentage",
            "Water_Intake (liters)",
            "Workout_Frequency (days/week)",
        ],
        "Model_8_vars": [
            "Session_Duration (hours)",
            "Avg_BPM",
            "Age",
            "Max_BPM",
            "Resting_BPM",
            "Weight (kg)",
            "Fat_Percentage",
            "Workout_Frequency (days/week)",
        ],
        "Model_3_vars": [
            "Session_Duration (hours)",
            "Avg_BPM",
            "Age",
        ],
    }

    y = df[y_col].to_numpy(dtype=float)
    rows = []
    for name, cols in model_specs.items():
        X = df[cols].to_numpy(dtype=float)
        res = fit_ols(X, y)
        rows.append(
            {
                "Model": name,
                "Num_Predictors": res["k"],
                "R2": round(res["R2"], 6),
                "Adj_R2": round(res["Adj_R2"], 6),
                "SSE": round(res["SSE"], 4),
                "Residual_Std_s": round(res["s"], 4),
            }
        )

    comparison_df = pd.DataFrame(rows)
    out_path = TABLES_DIR / "08_model_comparison.csv"
    comparison_df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"Đã xuất bảng so sánh mô hình tại: {out_path}")
    print(comparison_df.to_string(index=False))


if __name__ == "__main__":
    main()
