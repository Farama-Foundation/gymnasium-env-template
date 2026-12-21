import gymnasium as gym
from gymnasium.spaces import Box
from gymnasium.utils import RecordConstructorArgs
import numpy as np


class RelativePosition(gym.ObservationWrapper, RecordConstructorArgs):
    def __init__(self, env):
        RecordConstructorArgs.__init__(self)
        super().__init__(env)
        self.observation_space = Box(
            shape=(2,), low=-np.inf, high=np.inf, dtype=np.float32
        )

    def observation(self, obs):
        # cast to the dtype of the new observation space (the positions are integers)
        return (obs["target"] - obs["agent"]).astype(np.float32)
