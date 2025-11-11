import os
import pickle
from .settings import HIGH_SCORES_FILE

def load_high_scores():
    """Cargar puntuaciones altas desde el archivo o devolver puntuaciones por defecto"""
    default_scores = [100, 80, 60, 40, 20]  # Puntuaciones por defecto
    try:
        if os.path.exists(HIGH_SCORES_FILE):
            with open(HIGH_SCORES_FILE, 'rb') as f:
                return sorted(pickle.load(f), reverse=True)[:5]  # Devolver solo las 5 mejores
    except (IOError, EOFError, pickle.PickleError):
        pass
    return default_scores

def save_high_scores(scores):
    """Guardar puntuaciones altas en el archivo"""
    try:
        with open(HIGH_SCORES_FILE, 'wb') as f:
            pickle.dump(scores, f)
    except IOError:
        pass

def update_high_scores(new_score):
    """Actualizar las puntuaciones altas con la nueva puntuación si es una de las mejores"""
    scores = load_high_scores()
    scores.append(new_score)
    scores = sorted(scores, reverse=True)[:5]  # Mantener solo las 5 mejores
    save_high_scores(scores)
    return scores