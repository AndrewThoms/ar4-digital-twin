"""Course-recommended PPO training configuration."""


def make_config(seed=0, iterations=400):

    return {
        "seed": seed,
        "num_steps_per_env": 24,
        "max_iterations": iterations,
        "save_interval": 50,
        "obs_groups": {
            "actor": ["policy"],
            "critic": ["policy"],
        },
        "actor": {
            "class_name": "MLPModel",
            "hidden_dims": [256, 128, 64],
            "activation": "elu",
            "obs_normalization": True,
            "distribution_cfg": {
                "class_name": "GaussianDistribution",
                "init_std": 1.0,
            },
        },
        "critic": {
            "class_name": "MLPModel",
            "hidden_dims": [256, 128, 64],
            "activation": "elu",
            "obs_normalization": True,
        },
        "algorithm": {
            "class_name": "PPO",
            "value_loss_coef": 1.0,
            "use_clipped_value_loss": True,
            "clip_param": 0.2,
            "entropy_coef": 0.006,
            "num_learning_epochs": 5,
            "num_mini_batches": 4,
            "learning_rate": 1e-4,
            "schedule": "adaptive",
            "gamma": 0.98,
            "lam": 0.95,
            "desired_kl": 0.01,
            "max_grad_norm": 1.0,
        },
        "check_for_nan": True,
        "logger": "tensorboard",
        "experiment_name": "ar4_pick",
        "run_name": f"seed_{seed}",
    }
