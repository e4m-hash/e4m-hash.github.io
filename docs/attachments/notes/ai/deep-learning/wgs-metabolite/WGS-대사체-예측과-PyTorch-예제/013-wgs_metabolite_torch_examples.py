import torch
from torch import nn
from torch.nn import functional as F


class ResidualMLP(nn.Module):
    def __init__(self, n_taxa, n_metabolites, width=32):
        super().__init__()
        self.embed = nn.Linear(n_taxa, width)
        self.block = nn.Sequential(nn.Linear(width, width), nn.GELU(), nn.Linear(width, width))
        self.output = nn.Linear(width, n_metabolites)

    def forward(self, x):
        h = self.embed(x)
        return self.output(h + self.block(h))


class TaxonTokens(nn.Module):
    def __init__(self, n_taxa, width):
        super().__init__()
        self.taxon_id = nn.Parameter(torch.randn(n_taxa, width) * 0.02)
        self.abundance = nn.Linear(1, width, bias=False)

    def forward(self, x):
        return self.taxon_id + self.abundance(x.unsqueeze(-1))  # [B, D, E]


class SelfAttentionRegressor(nn.Module):
    def __init__(self, n_taxa, n_metabolites, width=32, heads=4):
        super().__init__()
        self.tokens = TaxonTokens(n_taxa, width)
        self.attention = nn.MultiheadAttention(width, heads, batch_first=True)
        self.output = nn.Linear(width, n_metabolites)

    def forward(self, x):
        taxa = self.tokens(x)
        context, _ = self.attention(taxa, taxa, taxa, need_weights=False)
        return self.output((taxa + context).mean(dim=1))


class CrossAttentionRegressor(nn.Module):
    def __init__(self, n_taxa, n_metabolites, width=32, heads=4):
        super().__init__()
        self.tokens = TaxonTokens(n_taxa, width)
        self.queries = nn.Parameter(torch.randn(n_metabolites, width) * 0.02)
        self.attention = nn.MultiheadAttention(width, heads, batch_first=True)
        self.output = nn.Linear(width, 1)

    def forward(self, x):
        taxa = self.tokens(x)  # [B, D, E]
        queries = self.queries.unsqueeze(0).expand(x.size(0), -1, -1)  # [B, M, E]
        context, _ = self.attention(queries, taxa, taxa, need_weights=False)
        return self.output(context).squeeze(-1)  # [B, M]


def pairwise_rank_loss(pred, target):
    # shortcut: all pairs in one comparable batch, sample pairs for large batches
    first, second = torch.triu_indices(pred.size(0), pred.size(0), offset=1, device=pred.device)
    target_diff = target[first] - target[second]  # [pairs, M]
    pred_diff = pred[first] - pred[second]
    valid = torch.isfinite(target_diff) & (target_diff != 0)
    loss = F.softplus(-target_diff[valid].sign() * pred_diff[valid])
    return loss.sum() / valid.sum().clamp_min(1)


def main():
    torch.manual_seed(7)
    B, D, M = 8, 6, 3
    hidden_width = 512
    x = torch.randn(B, D)  # toy data in place of transformed abundance
    y = torch.randn(B, M)  # toy data in place of measured metabolites

    def mlp():
        return nn.Sequential(nn.Linear(D, hidden_width), nn.GELU(), nn.Linear(hidden_width, M))

    models = {
        'Linear': nn.Linear(D, M),
        'MLP-value': mlp(),
        'MLP-rank': mlp(),
        'Bottleneck MLP': nn.Sequential(
            nn.Linear(D, hidden_width), nn.GELU(), nn.Linear(hidden_width, 2), nn.Linear(2, M)
        ),
        'Residual MLP': ResidualMLP(D, M),
        'Self-Attention': SelfAttentionRegressor(D, M),
        'Cross-Attention (1 head)': CrossAttentionRegressor(D, M, heads=1),
        'Cross-Attention (4 heads)': CrossAttentionRegressor(D, M, heads=4),
    }
    models['MLP-rank'].load_state_dict(models['MLP-value'].state_dict())
    models['Cross-Attention (4 heads)'].load_state_dict(models['Cross-Attention (1 head)'].state_dict())

    for name, model in models.items():
        optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
        optimizer.zero_grad()
        pred = model(x)
        assert pred.shape == y.shape
        loss = pairwise_rank_loss(pred, y) if name == 'MLP-rank' else F.mse_loss(pred, y)
        if name == 'Linear':
            loss = loss + 0.01 * model.weight.abs().sum() + 0.01 * model.weight.square().sum()
        assert torch.isfinite(loss)
        loss.backward()
        optimizer.step()
        print(f'{name:26s}  output={tuple(pred.shape)}  loss={loss.item():.4f}')

    ordered = torch.arange(4.0).reshape(-1, 1)
    assert pairwise_rank_loss(ordered, ordered) < pairwise_rank_loss(-ordered, ordered)
    assert pairwise_rank_loss(ordered, torch.zeros_like(ordered)).item() == 0
    model = models['Cross-Attention (4 heads)']
    queries = model.queries.unsqueeze(0).expand(B, -1, -1)
    taxa = model.tokens(x)
    with torch.no_grad():
        _, weights = model.attention(queries, taxa, taxa, average_attn_weights=False)
    assert weights.shape == (B, 4, M, D)
    torch.testing.assert_close(weights.sum(dim=-1), torch.ones(B, 4, M))
    print(f'Cross-Attention weights: {tuple(weights.shape)}')


if __name__ == '__main__':
    main()
