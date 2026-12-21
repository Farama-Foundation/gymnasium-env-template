import gymnasium as gym
from gymnasium.spaces import Box
from gymnasium.utils import RecordConstructorArgs


class RelativePosition(gym.ObservationWrapper, RecordConstructorArgs):
    def __init__(self, env):
        RecordConstructorArgs.__init__(self)
        super().__init__(env)
        agent, target = env.observation_space["agent"], env.observation_space["target"]
        # the smallest and largest possible differences between the two positions
        self.observation_space = Box(
            low=target.low - agent.high,
            high=target.high - agent.low,
            dtype=target.dtype,
        )

    def observation(self, obs):
        return obs["target"] - obs["agent"]
