# app/services/reporting.py
import io
from typing import Dict

import matplotlib.pyplot as plt
import numpy as np
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def plot_loss_distribution(losses: np.ndarray, var: float, es: float) -> bytes:
    """
    Creates loss distribution chart with marked VaR and ES.
    Returns image as PNG bytes.
    """
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(losses, bins=50, color="steelblue", alpha=0.7, density=True)
    ax.axvline(var, color="red", linestyle="--", label=f"VaR")
    ax.axvline(es, color="orange", linestyle="--", label=f"ES")
    ax.set_title("Portfolio Loss Distribution")
    ax.set_xlabel("Loss")
    ax.set_ylabel("Density")
    ax.legend()

    buf = io.BytesIO()
    plt.tight_layout()
    plt.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def generate_pdf_report(
    metrics: Dict[str, float],
    alpha: float,
) -> bytes:
    """
    Generates simple PDF report with risk metrics.
    """
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 50, "Risk Report")

    c.setFont("Helvetica", 12)
    c.drawString(50, height - 90, f"Confidence level: {alpha:.2f}")

    y = height - 130
    for name, value in metrics.items():
        c.drawString(50, y, f"{name}: {value:.4f}")
        y -= 20

    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer.read()
