"""One-dimensional plug-flow precursor kernel (manuscript Eqs. 1-6, Supplementary S1).

For delayed-neutron group i with decay constant lambda_i, core residence time tau_c
and external-loop residence time tau_l (mu = lambda_i tau_c, nu = lambda_i tau_l):

    A_i = (1 - exp(-nu)) / (1 - exp(-(mu + nu)))
    F_i = 1 - A_i * Int_0^1 phi(x) exp(-mu (1 - x)) dx
    beta_flow = sum_i beta_i F_i

phi(x) is the axial power shape normalized to unit mean over the active height,
x = 0 at the core inlet (bottom) and x = 1 at the outlet (top).
"""

from __future__ import annotations

import math

import numpy as np

TAU_CORE_S = 10.3
TAU_LOOP_S = 14.9


def loop_factor(mu: float, nu: float) -> float:
    return (1.0 - math.exp(-nu)) / (1.0 - math.exp(-(mu + nu)))


def retention_integral_direct(x, dx, phi, mu: float) -> float:
    """Midpoint-rule integral of phi(x) exp(-mu (1 - x)) over the detector bins."""
    return float(np.sum(phi * np.exp(-mu * (1.0 - x)) * dx))


def fourier_coefficients(x, dx, phi, k_max: int) -> np.ndarray:
    """Sine-series coefficients a_k = 2 Int phi(x) sin(k pi x) dx, k = 1..k_max."""
    k = np.arange(1, k_max + 1)[:, None]
    return 2.0 * np.sum(phi * np.sin(k * math.pi * x) * dx, axis=1)


def retention_integral_fourier(coefficients, mu: float) -> float:
    """Analytic mode integrals k pi (exp(-mu) - (-1)^k) / (mu^2 + k^2 pi^2)."""
    k = np.arange(1, len(coefficients) + 1)
    b = k * math.pi
    modes = b * (math.exp(-mu) - (-1.0) ** k) / (mu * mu + b * b)
    return float(np.dot(coefficients, modes))


def group_factors(x, dx, phi, lambdas, tau_c=TAU_CORE_S, tau_l=TAU_LOOP_S, method="direct", k_max=200):
    """Flow-corrected retention factors F_i for each delayed-neutron group."""
    coeffs = fourier_coefficients(x, dx, phi, k_max) if method == "fourier" else None
    factors = []
    for lam in lambdas:
        mu, nu = lam * tau_c, lam * tau_l
        if method == "direct":
            integral = retention_integral_direct(x, dx, phi, mu)
        elif method == "fourier":
            integral = retention_integral_fourier(coeffs, mu)
        else:
            raise ValueError(method)
        factors.append(1.0 - loop_factor(mu, nu) * integral)
    return np.array(factors)


def beta_flow(x, dx, phi, betas, lambdas, tau_c=TAU_CORE_S, tau_l=TAU_LOOP_S, method="direct", k_max=200) -> float:
    """Flow-effective delayed-neutron contribution (same units as betas)."""
    return float(np.dot(betas, group_factors(x, dx, phi, lambdas, tau_c, tau_l, method, k_max)))


def beta_flow_annular(annuli, betas, lambdas, tau_c=TAU_CORE_S, tau_l=TAU_LOOP_S, method="direct", k_max=60) -> float:
    """r-z version: power-fraction-weighted factors of the annular axial profiles."""
    factors = np.zeros(len(lambdas))
    for w, (x, dx, phi) in annuli:
        factors += w * group_factors(x, dx, phi, lambdas, tau_c, tau_l, method, k_max)
    return float(np.dot(betas, factors))
