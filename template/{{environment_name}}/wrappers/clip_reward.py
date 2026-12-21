import gymnasium as gym
import numpy as np
from gymnasium.utils import RecordConstructorArgs


class ClipReward(gym.RewardWrapper, RecordConstructorArgs):
    def __init__(self, env, min_reward, max_reward):
        RecordConstructorArgs.__init__(
            self, min_reward=min_reward, max_reward=max_reward
        )
        super().__init__(env)
        self.min_reward = min_reward
        self.max_reward = max_reward

    def reward(self, reward):
        return np.clip(reward, self.min_reward, self.max_reward)
