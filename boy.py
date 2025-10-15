from pico2d import load_image, get_time
from sdl2 import SDL_KEYDOWN, SDLK_SPACE, SDLK_RIGHT, SDL_KEYUP, SDLK_LEFT, SDLK_a

from state_machine import StateMachine

# 이벤트를 체크하는 함수들을 구현
def space_down(e):
    return e[0] == 'INPUT' and e[1].type == SDL_KEYDOWN and e[1].key == SDLK_SPACE

def time_out(e):
    return e[0] == 'TIME_OUT'

def right_down(e):
    return e[0] == 'INPUT' and e[1].type == SDL_KEYDOWN and e[1].key == SDLK_RIGHT

def left_down(e):
    return e[0] == 'INPUT' and e[1].type == SDL_KEYDOWN and e[1].key == SDLK_LEFT

def right_up(e):
    return e[0] == 'INPUT' and e[1].type == SDL_KEYUP and e[1].key == SDLK_RIGHT

def left_up(e):
    return e[0] == 'INPUT' and e[1].type == SDL_KEYUP and e[1].key == SDLK_LEFT

def press_a(e):
    return e[0] == 'INPUT' and e[1].type == SDL_KEYDOWN and e[1].key == SDLK_a


class AutoRun:

    def __init__(self, boy):
        self.boy = boy

    def enter(self, e): # e = motivating_event
        # RUN 상태에 들어올 때 dir 처리
        if press_a(e):   # 만약에 a 키를 눌러서 들어왔으면
            self.boy.dir = self.boy.face_dir = 1    # 오른쪽 방향으로 먼저 달리기 시작
        self.boy_wait_auto_run_start_time = get_time()  # AUTO_RUN 상태에 들어온 시간 기록

    def exit(self, e):
        pass

    def do(self):
        self.boy.frame = (self.boy.frame + 1) % 8
        self.boy.x += self.boy.dir * 10
        # 화면 바깥으로 나가지 않도록 처리
        if self.boy.x + 50 > 800:
            self.boy.dir = self.boy.face_dir = -1
        elif self.boy.x - 50 < 0:
            self.boy.dir = self.boy.face_dir = 1

        # AUTO_RUN 상태에서 5초가 지났으면
        if get_time() - self.boy_wait_auto_run_start_time > 5.0:
            # state_machine 에게 TIME_OUT 이벤트 전달!
            self.boy.state_machine.handle_state_event(('TIME_OUT', None))

    def draw(self):
        if self.boy.face_dir == 1: # right
            self.boy.image.clip_composite_draw(self.boy.frame * 100, 100, 100, 100, 0, '', self.boy.x, self.boy.y + 35, 200, 200)
        else: # face_dir == -1: # left
            self.boy.image.clip_composite_draw(self.boy.frame * 100, 0, 100, 100, 0, '', self.boy.x, self.boy.y + 35, 200, 200)


class Run:

    def __init__(self, boy):
        self.boy = boy

    def enter(self, e): # e = motivating_event
        # RUN 상태에 들어올 때 dir 처리
        if right_down(e) or left_up(e):   # 만약에 오른쪽 방향키를 눌러서 들어왔으면, 혹은 오른쪽 방향키를 누르면서 왼쪽 방향키를 올릴 때
            self.boy.dir = self.boy.face_dir = 1
        elif left_down(e) or right_up(e):  # 만약에 왼쪽 방향키를 눌러서 들어왔으면, 혹은 왼쪽 방향키를 누르면서 오른쪽 방향키를 올릴 때
            self.boy.dir = self.boy.face_dir = -1


    def exit(self, e):
        pass

    def do(self):
        self.boy.frame = (self.boy.frame + 1) % 8
        self.boy.x += self.boy.dir * 5

    def draw(self):
        if self.boy.face_dir == 1: # right
            self.boy.image.clip_draw(self.boy.frame * 100, 100, 100, 100, self.boy.x, self.boy.y)
        else: # face_dir == -1: # left
            self.boy.image.clip_draw(self.boy.frame * 100, 0, 100, 100, self.boy.x, self.boy.y)


class Sleep:

    def __init__(self, boy):
        self.boy = boy

    def enter(self, e):
        self.boy.dir = 0

    def exit(self, e):
        pass

    def do(self):
        self.boy.frame = (self.boy.frame + 1) % 8

    def draw(self):
        if self.boy.face_dir == 1: # right
            self.boy.image.clip_composite_draw(self.boy.frame * 100, 300, 100, 100, 3.141592 / 2, '', self.boy.x - 25, self.boy.y - 25, 100, 100)
        else: # face_dir == -1: # left
            self.boy.image.clip_composite_draw(self.boy.frame * 100, 200, 100, 100, -3.141592 / 2, '', self.boy.x + 25, self.boy.y - 25, 100, 100)


class Idle:

    def __init__(self, boy):
        self.boy = boy

    def enter(self, e):
        self.boy.dir = 0
        self.boy.wait_start_time = get_time()   # IDLE 상태에 들어온 시간 기록

    def exit(self, e):
        pass

    def do(self):
        self.boy.frame = (self.boy.frame + 1) % 8
        # IDLE 상태에서 3초가 지났으면
        if get_time() - self.boy.wait_start_time > 3.0:
            # state_machine 에게 TIME_OUT 이벤트 전달
            self.boy.state_machine.handle_state_event(('TIME_OUT', None))

    def draw(self):
        if self.boy.face_dir == 1: # right
            self.boy.image.clip_draw(self.boy.frame * 100, 300, 100, 100, self.boy.x, self.boy.y)
        else: # face_dir == -1: # left
            self.boy.image.clip_draw(self.boy.frame * 100, 200, 100, 100, self.boy.x, self.boy.y)


class Boy:
    def __init__(self):
        self.x, self.y = 400, 90
        self.frame = 0
        self.face_dir = 1
        self.dir = 0
        self.image = load_image('animation_sheet.png')

        self.IDLE = Idle(self)
        self.SLEEP = Sleep(self)    # 새로운 SLEEP 상태 생성
        self.RUN = Run(self)        # 새로운 RUN 상태 생성
        self.AUTO_RUN = AutoRun(self)   # 새로운 AUTO_RUN 상태 생성
        self.state_machine = StateMachine(
            self.IDLE,  # 시작 상태는 IDLE 상태
            {
                # SLEEP 상태에서 space_down 이벤트가 발생하면 IDLE 상태가 됨
                self.SLEEP : {space_down : self.IDLE},
                # IDLE 상태에서 time_out 이벤트가 발생하면 SLEEP 상태가 됨
                # IDLE 상태(RUN 상태에서 양쪽 방향키를 동시에 눌렀을 때)에서 한 쪽 방향키를 떼었을 때 반대 방향으로 달리게 하기 위해서 right_down, right_up, left_down, left_up 이벤트도 추가, a키를 누르면 AUTO_RUN 상태로 변환!
                self.IDLE : {time_out : self.SLEEP, right_down : self.RUN, right_up : self.RUN, left_down : self.RUN, left_up : self.RUN, press_a : self.AUTO_RUN},
                # 여기서 right_down 과 left_down 은 RUN 상태에서 반대 방향키를 눌렀을 때 IDLE 상태로 가게 되는 경우이다.
                self.RUN : {right_down : self.IDLE, right_up : self.IDLE, left_down : self.IDLE, left_up : self.IDLE},
                # AUTO_RUN 상태에서는 time_out 이벤트가 발생하면 IDLE 상태가 되고, right_down, left_down 이벤트가 발생하면 RUN 상태가 된다.
                self.AUTO_RUN : {time_out : self.IDLE, right_down : self.RUN, left_down : self.RUN},
            }
        )

    def update(self):
        self.state_machine.update()

    def handle_event(self, event):
        # 들어온 외부 키 입력 등을 상태 머신에게 전달하기 위해서
        # 튜플화시킨 후, 전달
        self.state_machine.handle_state_event(('INPUT', event))

    def draw(self):
        self.state_machine.draw()
