"""Surrogate models for both safety factors (learned on log values)."""
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split
from sklearn.multioutput import MultiOutputRegressor

from ml_data import features

TARGETS = ["bending_sf", "contact_sf"]


def split(df):
    return train_test_split(features(df), np.log(df[TARGETS]), test_size=0.2, random_state=0)


def train_ml(df):
    xa, xb, ya, yb = split(df)
    model = MultiOutputRegressor(HistGradientBoostingRegressor(random_state=0)).fit(xa, ya)
    return model, r2_score(yb, model.predict(xb))


def train_deep(df, epochs=300):
    """PyTorch network; uses CUDA when a GPU is available. Needs `pip install torch`."""
    import torch
    from torch import nn

    device = "cuda" if torch.cuda.is_available() else "cpu"
    torch.manual_seed(0)
    xa, xb, ya, yb = split(df)
    mean, std = xa.mean(), xa.std()

    def tensor(a):
        return torch.tensor(np.asarray(a), dtype=torch.float32, device=device)

    x, y = tensor((xa - mean) / std), tensor(ya)
    net = nn.Sequential(nn.Linear(x.shape[1], 64), nn.SiLU(), nn.Linear(64, 64), nn.SiLU(),
                        nn.Linear(64, 2)).to(device)
    opt = torch.optim.Adam(net.parameters(), lr=0.01)
    for _ in range(epochs):
        opt.zero_grad()
        nn.functional.mse_loss(net(x), y).backward()
        opt.step()
    with torch.no_grad():
        pred = net(tensor((xb - mean) / std)).cpu().numpy()
    return net, r2_score(yb, pred), device
