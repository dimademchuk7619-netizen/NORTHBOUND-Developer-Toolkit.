"""Transparent heuristic score, not a performance benchmark."""
from .project import audit_project


def health(root):
    data = audit_project(root)
    weights = {'info': 1, 'warning': 5, 'error': 15}
    counts = data['summary']
    penalty = sum(weights.get(k, 0) * v for k, v in counts.items()) + 15 * len(data['errors'])
    return {'score': max(0, 100 - penalty), 'weights': weights, 'penalty': penalty, 'summary': counts, 'findings': data['findings'], 'errors': data['errors'], 'complete': not data['errors']}
