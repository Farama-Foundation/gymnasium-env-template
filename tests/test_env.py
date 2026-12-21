import importlib

import pip
import os
from utils import GenerateTemplate, TEMPLATE_LOC
import numpy as np

import toml  # type: ignore
import gymnasium
from gymnasium.utils.env_checker import check_env
from gymnasium.wrappers import FlattenObservation
import sys

# `check_env` also renders in "human" mode, which needs a display without this
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")


def test_run_env():
    with GenerateTemplate():
        environment_loc = TEMPLATE_LOC.joinpath("pyproject.toml")
        env_vars = toml.load(environment_loc)
        env_name = env_vars.get("project").get("name")

        tmp_path = os.getcwd()
        os.chdir(TEMPLATE_LOC)
        pip.main(["uninstall", env_name, "-y"])
        pip.main(["install", "-e", "."])
        sys.path.append(str(TEMPLATE_LOC))
        importlib.import_module(env_name, package=None)

        env = gymnasium.make(f"{env_name}/GridWorld-v0")
        assert env.spec.max_episode_steps == 300
        check_env(env.unwrapped)

        # Actions use the NumPy [row, col] convention: right, up, left, down
        directions = [[0, 1], [-1, 0], [0, -1], [1, 0]]
        for action, direction in enumerate(directions):
            env.reset(seed=42)
            env.unwrapped._agent_location = np.array([2, 2])
            obs, *_ = env.step(action)
            np.testing.assert_array_equal(obs["agent"], np.add([2, 2], direction))

        wrapped_env = FlattenObservation(env)
        out1, out2 = wrapped_env.reset(seed=42)
        np.testing.assert_array_equal(out1, [0, 3, 3, 2])
        assert out2 == {"distance": 4.0}

        wrappers = importlib.import_module(f"{env_name}.wrappers")
        wrapped_env = wrappers.RelativePosition(env)
        out1, out2 = wrapped_env.reset(seed=42)
        np.testing.assert_array_equal(out1, [3, -1])
        assert wrapped_env.observation_space.contains(out1)
        assert wrapped_env.observation_space == gymnasium.spaces.Box(
            -4, 4, shape=(2,), dtype=int
        )
        assert out2 == {"distance": 4.0}

        # The wrappers record their arguments, so `env.spec` can recreate them
        remade_env = gymnasium.make(wrapped_env.spec)
        np.testing.assert_array_equal(remade_env.reset(seed=42)[0], out1)
        clipped_env = gymnasium.make(wrappers.ClipReward(env, 0, 0.5).spec)
        assert (clipped_env.min_reward, clipped_env.max_reward) == (0, 0.5)

        # Cleanup
        del sys.modules[env_name]
        sys.path.remove(str(TEMPLATE_LOC))
        pip.main(["uninstall", env_name, "-y"])
        os.chdir(tmp_path)
