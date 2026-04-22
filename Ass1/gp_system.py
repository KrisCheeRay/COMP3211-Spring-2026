# Rui CAI COMP-3211 Assignment1-Q3: GP_Sys
from __future__ import annotations

import argparse
import csv
import math
import random
from dataclasses import dataclass
from typing import List, Tuple, Optional, Iterable



def load_training_set(path: str) -> Tuple[List[List[float]], List[int]]:
    """
    Load CSV with rows: x1,...,xn,l
    No header assumed. If there is a header, it will be ignored if parsing fails.
    Returns X (list of feature vectors) and y (list of labels 0/1).
    """
    X: List[List[float]] = []
    y: List[int] = []

    with open(path, "r", newline="") as f:
        reader = csv.reader(f)
        for row_idx, row in enumerate(reader):
            if not row:
                continue
            try:
                vals = [float(v.strip()) for v in row]
            except ValueError:
                continue

            if len(vals) < 2:
                continue

            *features, label = vals
            lbl = int(round(label))
            if lbl not in (0, 1):
                continue
            X.append(features)
            y.append(lbl)

    if not X:
        raise ValueError(f"No usable data rows found in {path}")

    n = len(X[0])
    for i, xi in enumerate(X):
        if len(xi) != n:
            raise ValueError(f"Inconsistent feature length at row {i}: {len(xi)} vs {n}")

    return X, y

@dataclass
class Program:
    """A candidate perceptron program: weights and threshold."""
    w: List[float]
    theta: float

    def copy(self) -> "Program":
        return Program(self.w[:], float(self.theta))


def perceptron_predict(p: Program, x: List[float]) -> int:
    s = 0.0
    for wi, xi in zip(p.w, x):
        s += wi * xi
    return 1 if s >= p.theta else 0

#####Fiteness Function#####
def accuracy_fitness(p: Program, X: List[List[float]], y: List[int]) -> float:
    """
    Fitness = accuracy (0..1) on training data.
    A tiny tie-breaker encourages smaller magnitude parameters to reduce overfitting
    and stabilize evolution (still dominated by accuracy).
    """
    correct = 0
    for xi, yi in zip(X, y):
        if perceptron_predict(p, xi) == yi:
            correct += 1
    acc = correct / len(y)

    l2 = 0.0
    for wi in p.w:
        l2 += wi * wi
    l2 += p.theta * p.theta
    reg = 1e-6 * l2
    return acc - reg
#####Fiteness Function#####

#####Crossover Operator#####
def uniform_crossover(a: Program, b: Program, rng: random.Random) -> Program:
    """
    Uniform crossover: for each gene (each weight and theta),
    choose from parent A or B with p=0.5.
    """
    assert len(a.w) == len(b.w)
    child_w = []
    for wa, wb in zip(a.w, b.w):
        child_w.append(wa if rng.random() < 0.5 else wb)
    child_theta = a.theta if rng.random() < 0.5 else b.theta
    return Program(child_w, child_theta)
#####Crossover Operator#####


#####Copy Operation#####
def copy_operator(p: Program) -> Program:
    """Return an exact copy of the program."""
    return p.copy()
#####Copy Operation#####

#####Mutation Operator#####
def gaussian_mutation(p: Program,
                      rng: random.Random,
                      gene_mutation_prob: float,
                      sigma: float,
                      clip_abs: Optional[float] = None) -> Program:
    """
    Mutate by adding N(0, sigma) noise to each gene independently with probability gene_mutation_prob.
    Optionally clip genes to [-clip_abs, clip_abs] for stability.
    """
    q = p.copy()
    for i in range(len(q.w)):
        if rng.random() < gene_mutation_prob:
            q.w[i] += rng.gauss(0.0, sigma)
    if rng.random() < gene_mutation_prob:
        q.theta += rng.gauss(0.0, sigma)

    if clip_abs is not None:
        q.w = [max(-clip_abs, min(clip_abs, wi)) for wi in q.w]
        q.theta = max(-clip_abs, min(clip_abs, q.theta))
    return q
#####Mutation Operator#####


######Initial Generation######
def init_population(pop_size: int,
                    n_features: int,
                    rng: random.Random,
                    w_range: float,
                    theta_range: float) -> List[Program]:
    """
    Initialize population with weights ~ Uniform(-w_range, w_range),
    theta ~ Uniform(-theta_range, theta_range).
    """
    pop: List[Program] = []
    for _ in range(pop_size):
        w = [rng.uniform(-w_range, w_range) for _ in range(n_features)]
        theta = rng.uniform(-theta_range, theta_range)
        pop.append(Program(w, theta))
    return pop
#######Initial Generation######


def tournament_select(pop: List[Program],
                      fitnesses: List[float],
                      rng: random.Random,
                      k: int) -> Program:
    """Tournament selection (pick best among k random individuals)."""
    best_idx = None
    for _ in range(k):
        i = rng.randrange(len(pop))
        if best_idx is None or fitnesses[i] > fitnesses[best_idx]:
            best_idx = i
    assert best_idx is not None
    return pop[best_idx]

#####Stopping Criteria#####
@dataclass
class StopConfig:
    max_generations: int
    target_accuracy: float  
    patience: int           
#####Stopping Criteria#####

@dataclass
class GAConfig:
    pop_size: int = 300
    elite_frac: float = 0.05
    tournament_k: int = 5
    crossover_prob: float = 0.9
    gene_mutation_prob: float = 0.15
    mutation_sigma: float = 0.5
    clip_abs: float = 20.0
    w_range: float = 2.0
    theta_range: float = 2.0


def evolve_perceptron(X: List[List[float]],
                      y: List[int],
                      rng: random.Random,
                      ga: GAConfig,
                      stop: StopConfig,
                      verbose: bool = True) -> Tuple[Program, float, int]:
    n_features = len(X[0])
    pop = init_population(ga.pop_size, n_features, rng, ga.w_range, ga.theta_range)

    best_prog: Optional[Program] = None
    best_fit = -1e18
    best_acc = 0.0
    best_gen = 0
    no_improve = 0

    elite_n = max(1, int(round(ga.elite_frac * ga.pop_size)))

    for gen in range(stop.max_generations):
        fits = [accuracy_fitness(p, X, y) for p in pop]

        gen_best_idx = max(range(len(pop)), key=lambda i: fits[i])
        gen_best = pop[gen_best_idx]
        gen_best_fit = fits[gen_best_idx]

        correct = 0
        for xi, yi in zip(X, y):
            if perceptron_predict(gen_best, xi) == yi:
                correct += 1
        gen_best_acc = correct / len(y)

        if gen_best_fit > best_fit + 1e-12:
            best_fit = gen_best_fit
            best_prog = gen_best.copy()
            best_acc = gen_best_acc
            best_gen = gen
            no_improve = 0
        else:
            no_improve += 1

        if verbose and (gen == 0 or (gen + 1) % 10 == 0):
            avg_fit = sum(fits) / len(fits)
            print(f"[gen {gen:4d}] best_acc={gen_best_acc:.4f}  best_fit={gen_best_fit:.6f}  avg_fit={avg_fit:.6f}")

        if best_acc >= stop.target_accuracy:
            if verbose:
                print(f"Stopping early: reached target_accuracy={stop.target_accuracy:.4f} at gen {gen}")
            break

        if no_improve >= stop.patience:
            if verbose:
                print(f"Stopping early: no improvement for {stop.patience} generations (best at gen {best_gen})")
            break


        elite_indices = sorted(range(len(pop)), key=lambda i: fits[i], reverse=True)[:elite_n]
        next_pop: List[Program] = [pop[i].copy() for i in elite_indices]

        while len(next_pop) < ga.pop_size:
            parent1 = tournament_select(pop, fits, rng, ga.tournament_k)
            parent2 = tournament_select(pop, fits, rng, ga.tournament_k)

            if rng.random() < ga.crossover_prob:
                child = uniform_crossover(parent1, parent2, rng)
            else:
                child = copy_operator(parent1)

            child = gaussian_mutation(child, rng,
                                     gene_mutation_prob=ga.gene_mutation_prob,
                                     sigma=ga.mutation_sigma,
                                     clip_abs=ga.clip_abs)

            next_pop.append(child)

        pop = next_pop

    assert best_prog is not None
    return best_prog, best_acc, best_gen


def format_program(p: Program) -> str:
    """
    Format as (w1, ..., wn, theta) with 6 decimal places.
    """
    parts = [f"{wi:.6f}" for wi in p.w] + [f"{p.theta:.6f}"]
    return "(" + ", ".join(parts) + ")"


def main() -> None:
    ap = argparse.ArgumentParser(description="Genetic Programming system for evolving a perceptron.")
    ap.add_argument("--train", required=True, help="Path to gp-training-set.csv")
    ap.add_argument("--seed", type=int, default=3211, help="Random seed for reproducibility")
    ap.add_argument("--pop", type=int, default=300, help="Population size")
    ap.add_argument("--gens", type=int, default=400, help="Max generations")
    ap.add_argument("--target", type=float, default=1.0, help="Target accuracy for early stop")
    ap.add_argument("--patience", type=int, default=80, help="Stop if no improvement for this many generations")
    ap.add_argument("--quiet", action="store_true", help="Less logging")
    args = ap.parse_args()

    rng = random.Random(args.seed)
    X, y = load_training_set(args.train)

    ga = GAConfig(pop_size=args.pop)
    stop = StopConfig(max_generations=args.gens, target_accuracy=args.target, patience=args.patience)

    best_prog, best_acc, best_gen = evolve_perceptron(X, y, rng, ga, stop, verbose=(not args.quiet))

    print("\n=== BEST PROGRAM FOUND ===")
    print(f"best_gen = {best_gen}")
    print(f"training_accuracy = {best_acc:.4f} ({int(round(best_acc*len(y)))}/{len(y)})")
    print("program (w1..wn, theta) =")
    print(format_program(best_prog))


if __name__ == "__main__":
    main()
