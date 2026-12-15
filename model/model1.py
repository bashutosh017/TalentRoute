import copy
import polars as pl
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from sklearn.preprocessing import MultiLabelBinarizer, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

df = pl.read_csv(r"D:\Projects\TalentRoute\datasets\Cleaned_data.csv")
df = df.drop_nulls(subset=["core_skills", "career_path", "industry_domain"])
df = df.fill_null("")
df = df.filter(
    (pl.col("core_skills").str.strip_chars() != "") |
    (pl.col("tools_certifications").str.strip_chars() != "")
)

df = df.with_columns(
    pl.len().over(["core_skills", "soft_skills", "tools_certifications", "career_path"]).alias("cnt")
).sort("cnt", descending=True).unique(
    subset=["core_skills", "soft_skills", "tools_certifications"],
    keep="first"
).drop("cnt")

multi_cat = ["core_skills", "soft_skills", "tools_certifications"]
X_multi = []
mlbs = {}

for col in multi_cat:
    split_items = [[s.strip() for s in row.split(";") if s.strip()] if row else [] for row in df[col].to_list()]
    mlb = MultiLabelBinarizer()
    encoded = mlb.fit_transform(split_items)
    X_multi.append(encoded)
    mlbs[col] = mlb

X = np.hstack(X_multi)

career = LabelEncoder()
y_career = career.fit_transform(df["career_path"].to_list())

industry = LabelEncoder()
y_industry = industry.fit_transform(df["industry_domain"].to_list())

X_train, X_test, yc_train, yc_test, yi_train, yi_test = train_test_split(
    X, y_career, y_industry, test_size=0.2, random_state=42
)

class CareerDataset(Dataset):
    def __init__(self, features, career_targets, industry_targets):
        self.X = torch.tensor(features, dtype=torch.float32)
        self.y_career = torch.tensor(career_targets, dtype=torch.long)
        self.y_industry = torch.tensor(industry_targets, dtype=torch.long)

    def __len__(self):
        return len(self.X)

    def __getitem__(self, idx):
        return self.X[idx], self.y_career[idx], self.y_industry[idx]

train_loader = DataLoader(CareerDataset(X_train, yc_train, yi_train), batch_size=32, shuffle=True)

class CareerPredictor(nn.Module):
    def __init__(self, input_dim, num_careers, num_industries):
        super().__init__()
        self.shared_layers = nn.Sequential(
            nn.Linear(input_dim, 128),
            nn.ReLU(),
            nn.Dropout(0.35),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Dropout(0.25)
        )
        self.head_career = nn.Linear(64, num_careers)
        self.head_industry = nn.Linear(64, num_industries)

    def forward(self, x):
        features = self.shared_layers(x)
        out_career = self.head_career(features)
        out_industry = self.head_industry(features)
        return out_career, out_industry

model = CareerPredictor(
    input_dim=X.shape[1],
    num_careers=len(career.classes_),
    num_industries=len(industry.classes_)
)

criterion = nn.CrossEntropyLoss(label_smoothing=0.05)
optimizer = torch.optim.AdamW(model.parameters(), lr=0.0015, weight_decay=1e-3)
scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=50)

best_score = 0.0
best_weights = copy.deepcopy(model.state_dict())
test_X = torch.tensor(X_test, dtype=torch.float32)

for epoch in range(50):
    model.train()
    for batch_X, batch_yc, batch_yi in train_loader:
        optimizer.zero_grad()
        pred_career, pred_industry = model(batch_X)
        loss_c = criterion(pred_career, batch_yc)
        loss_i = criterion(pred_industry, batch_yi)
        total_loss = loss_c + loss_i
        total_loss.backward()
        optimizer.step()

    scheduler.step()

    model.eval()
    with torch.no_grad():
        val_c, val_i = model(test_X)
        val_acc_c = accuracy_score(yc_test, torch.argmax(val_c, dim=1).numpy())
        val_acc_i = accuracy_score(yi_test, torch.argmax(val_i, dim=1).numpy())
        combined = (val_acc_c + val_acc_i) / 2.0
        if combined > best_score:
            best_score = combined
            best_weights = copy.deepcopy(model.state_dict())

    if (epoch + 1) % 10 == 0:
        print(f"Epoch {epoch+1}/50 | Loss: {total_loss.item():.4f} | Best Val Avg: {best_score*100:.2f}%")

model.load_state_dict(best_weights)
model.eval()
with torch.no_grad():
    logits_c, logits_i = model(test_X)

    pred_c = torch.argmax(logits_c, dim=1).numpy()
    pred_i = torch.argmax(logits_i, dim=1).numpy()

    acc_c = accuracy_score(yc_test, pred_c) * 100
    acc_i = accuracy_score(yi_test, pred_i) * 100

    top3_c = torch.topk(logits_c, k=3, dim=1).indices.numpy()
    top3_i = torch.topk(logits_i, k=3, dim=1).indices.numpy()
    top3_acc_c = np.mean([yc_test[idx] in top3_c[idx] for idx in range(len(yc_test))]) * 100
    top3_acc_i = np.mean([yi_test[idx] in top3_i[idx] for idx in range(len(yi_test))]) * 100

    print(f"\nBest Top-1 Test Accuracy -> Career Path: {acc_c:.2f}% | Industry Domain: {acc_i:.2f}%")
    print(f"Best Top-3 Test Accuracy -> Career Path: {top3_acc_c:.2f}% | Industry Domain: {top3_acc_i:.2f}%")

    sample_X = test_X[:5]
    s_logits_c, s_logits_i = model(sample_X)
    probs_c = torch.softmax(s_logits_c / 1.4, dim=1)
    probs_i = torch.softmax(s_logits_i / 1.4, dim=1)

    top_pc, top_ic = torch.topk(probs_c, k=3, dim=1)
    top_pi, top_ii = torch.topk(probs_i, k=3, dim=1)

    picked_c = top_ic[torch.arange(5), torch.multinomial(top_pc, 1).squeeze()].numpy()
    picked_i = top_ii[torch.arange(5), torch.multinomial(top_pi, 1).squeeze()].numpy()

    print("\n--- Sample Diverse Predictions ---")
    for c, i in zip(career.inverse_transform(picked_c), industry.inverse_transform(picked_i)):
        print(f"Career Path: {c}  |  Industry Domain: {i}")


import joblib

torch.save({
    "model_state_dict": model.state_dict(),
    "input_dim": X.shape[1],
    "num_careers": len(career.classes_),
    "num_industries": len(industry.classes_),
}, "TalentRoute_model.pth")

joblib.dump({
    "mlbs": mlbs,
    "career": career,
    "industry": industry,
}, "TalentRoute_encoders.joblib")

print("Saved TalentRoute_model.pth and TalentRoute_encoders.joblib successfully.")
