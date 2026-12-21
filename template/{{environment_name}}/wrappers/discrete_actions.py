import gymnasium as gym
from gymnasium.spaces import Discrete
from gymnasium.utils import RecordConstructorArgs


class DiscreteActions(gym.ActionWrapper, RecordConstructorArgs):
    def __init__(self, env, disc_to_cont):
        RecordConstructorArgs.__init__(self, disc_to_cont=disc_to_cont)
        super().__init__(env)
        self.disc_to_cont = disc_to_cont
        self.action_space = Discrete(len(disc_to_cont))

    def action(self, act):
        return self.disc_to_cont[act]
