# 导入库
import math
import random
import sys
import time

from PyQt5.Qt import *
from PyQt5.QtGui import *
from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from game import Ui_MainWindow


# 自定义线程类
class MyThread(QThread):
    # 定义一个信号
    mythread = pyqtSignal()

    # 重写run方法
    def run(self):
        # 发射信号
        self.mythread.emit()


class MyWindow(QMainWindow, Ui_MainWindow):
    def __init__(self, parent=None):
        QMainWindow.__init__(self, parent=parent)
        self.setupUi(self)

        self.tick()
        self.substance_list = []
        self.substance_button_list = []
        self.creature_list = []
        self.creature_button_list = []
        self.mutant = 10
        self.sun = 0
        self.creature_number = 0
        self.killer_fish = False
        self.pushButton_4.setEnabled(False)
        self.pushButton_5.setEnabled(False)
        self.pushButton_6.setEnabled(False)
        self.stop_sign = True
        self.CORAL = False
        self.Cyanobacteria = False

        self.signal()
        # 生物运动
        self.creature_update_Thread = MyThread()
        self.creature_update_Thread.mythread.connect(self.creature_state_update)

        # 物质消耗
        self.Natural_consumption_Thread = MyThread()
        self.Natural_consumption_Thread.mythread.connect(self.Natural_consumption)

        # 物质状态
        self.substance_shape_update_Thread = MyThread()
        self.substance_shape_update_Thread.mythread.connect(self.substance_shape_update)

        # 食物与水
        self.creature_hungry_update_Thread = MyThread()
        self.creature_hungry_update_Thread.mythread.connect(self.creature_hungry_update)

    def signal(self):
        self.pushButton.clicked.connect(self.set_substance_water)
        self.pushButton_2.clicked.connect(self.set_substance_organic)
        self.pushButton_3.clicked.connect(self.set_creature_bacteria)
        self.pushButton_3.setToolTip(f'一只可爱的原始虫，有着进化和分裂的能力，消耗2点变异点数（谁不是从这做起呢？）')
        self.pushButton_4.clicked.connect(self.set_creature_killer_fish)
        self.pushButton_5.clicked.connect(self.set_creature_Cyanobacteria)
        self.pushButton_6.clicked.connect(self.set_creature_CORAL)
        self.pushButton_7.clicked.connect(self.stop)

    # 水
    def set_substance_water(self):
        substance_water = Substance('原始汤', 5, random.randint(100, 150),0, random.randint(0, 650), random.randint(120, 600))
        self.btn = QPushButton(f'{substance_water.type}', self)
        self.btn.setGeometry(substance_water.x, substance_water.y, substance_water.weight, substance_water.weight)
        self.btn.setStyleSheet("QPushButton { background-color: #E0EEEE; }")
        self.substance_list.append(substance_water)
        self.substance_button_list.append(self.btn)
        self.btn.show()

    # 有机物
    def set_substance_organic(self):
        substance_organic = Substance('菌毯', 20, random.randint(20, 30),0, random.randint(0, 650),random.randint(120, 600))
        self.btn = QPushButton(f'{substance_organic.type}', self)
        self.btn.setGeometry(substance_organic.x, substance_organic.y, substance_organic.weight,
                             substance_organic.weight)
        self.btn.setStyleSheet("QPushButton { background-color: green; border-radius: 0; }")
        self.substance_list.append(substance_organic)
        self.substance_button_list.append(self.btn)
        self.btn.show()
    # 糖原
    def set_substance_Glycogen(self,x,y,weight):
        substance_organic = Substance('糖原', 30, weight,0, x,y,is_costAble=False)
        self.btn = QPushButton(f'{substance_organic.type}', self)
        self.btn.setGeometry(substance_organic.x, substance_organic.y, substance_organic.weight,
                             substance_organic.weight)
        self.btn.setStyleSheet("QPushButton { background-color: #00FF00; border-radius: 0; }")
        self.substance_list.append(substance_organic)
        self.substance_button_list.append(self.btn)
        self.btn.show()

    # 更新物质属性
    def substance_shape_update(self):
        for substance_item in self.substance_button_list[:]:
            min_weight = 10  # 假设最小值为10
            index = self.substance_button_list.index(substance_item)
            if self.substance_list[index].weight < min_weight:
                substance_item.setVisible(False)
                self.substance_list[index].weight = 0
                continue
            substance_item.setGeometry(self.substance_list[index].x,
                                       self.substance_list[index].y,
                                       self.substance_list[index].weight,
                                       self.substance_list[index].weight)
            substance_item.setToolTip(f'质量：{self.substance_list[index].weight}千克')

    # 物质自然消耗
    # 物质自然消耗
    def Natural_consumption(self):
        if len(self.substance_list) != 0:
            for i in self.substance_list[:]:
                # 如果是“尸”物质，特殊处理
                if i.type == '尸':
                    # 设置消耗速度，假设每次减少 1~3 的重量
                    i.weight -= random.randint(1, 3)
                    index = self.substance_list.index(i)
                    if i.weight <= 0:
                        # 当尸体重量耗尽，移除尸体和按钮
                        self.substance_list.pop(index)
                        corpse_btn = self.substance_button_list.pop(index)
                        corpse_btn.setVisible(False)  # 隐藏按钮
                        continue  # 跳过本次循环
                else:
                    # 对其他物质的自然消耗
                    if i.is_costAble:
                        if random.randint(0, 1) == 0:
                            i.weight -= random.randint(0, 5)

    # 细菌
    def set_creature_bacteria(self):
        if self.mutant<2:
            self.textBrowser.append('【没钱了朋友】')
        else:
            family = random.randint(0,6)
            creature_bacteria = Creature('原始虫', 10, 10, 'organic', 'normal', random.randint(0, 650), random.randint(120, 600),
                                         10, 0, 10, family, 30,10,self.random_color(family))  # 初始体积为30
            self.btn = QPushButton('虫', self)
            self.btn.setGeometry(creature_bacteria.x, creature_bacteria.y, creature_bacteria.weight,
                                 creature_bacteria.weight*0.6)
            self.btn.setStyleSheet(f"QPushButton {{ background-color: {creature_bacteria.color} }}")
            self.creature_list.append(creature_bacteria)
            self.creature_button_list.append(self.btn)
            self.btn.clicked.connect(lambda :self.broadcast('原始虫',creature_bacteria.speed,creature_bacteria.age,creature_bacteria.weight,creature_bacteria.energy_upper_limit,creature_bacteria.family,creature_bacteria.energy_lose))
            self.btn.show()
            self.mutant-=2
    # 噬虫鱼
    def set_creature_killer_fish(self):
        if self.mutant<50:
            self.textBrowser.append('【没钱了朋友】')
        else:
            family = random.randint(0,6)
            creature_bacteria = Creature('噬虫鱼', 15, 10, 'organic', 'normal', random.randint(0, 650), random.randint(120, 600),
                                         20, 0, 10, family, 45,20,self.random_color(family),True)  # 初始体积为30
            self.btn = QPushButton('鱼', self)
            self.btn.setGeometry(creature_bacteria.x, creature_bacteria.y, creature_bacteria.weight,
                                 creature_bacteria.weight)
            self.btn.setStyleSheet(f"QPushButton {{ background-color: {creature_bacteria.color} }}")
            self.creature_list.append(creature_bacteria)
            self.creature_button_list.append(self.btn)
            self.btn.clicked.connect(lambda :self.broadcast('噬虫鱼',creature_bacteria.speed,creature_bacteria.age,creature_bacteria.weight,creature_bacteria.energy_upper_limit,creature_bacteria.family,creature_bacteria.energy_lose))
            self.btn.show()
            self.mutant-=50
    # 蓝藻
    def set_creature_Cyanobacteria(self):
        if self.mutant<0:
            self.textBrowser.append('【没钱了朋友】')
        else:
            family = random.randint(0,6)
            creature_bacteria = Creature('蓝藻', 15, 10, 'organic', 'normal', random.randint(0, 650), random.randint(120, 600),
                                         20, 0, 10, 7, 30,20,self.random_color(family),False,is_AbleToMove=False,is_Autotrophic=True)  # 初始体积为30,不会饿
            self.btn = QPushButton('藻', self)
            self.btn.setGeometry(creature_bacteria.x, creature_bacteria.y, creature_bacteria.weight,
                                 creature_bacteria.weight)
            self.btn.setStyleSheet(f"QPushButton {{ background-color: #BBFFFF }}")
            self.creature_list.append(creature_bacteria)
            self.creature_button_list.append(self.btn)
            self.btn.clicked.connect(lambda :self.broadcast('蓝藻',creature_bacteria.speed,creature_bacteria.age,creature_bacteria.weight,creature_bacteria.energy_upper_limit,creature_bacteria.family,creature_bacteria.energy_lose))
            self.btn.show()
            self.mutant-=0

    # 发光珊瑚
    def set_creature_CORAL(self):
        if self.mutant<0:
            self.textBrowser.append('【没钱了朋友】')
        else:
            family = random.randint(0,6)
            creature_bacteria = Creature('发光珊瑚', 0, 10, 'organic', 'normal', random.randint(0, 650), random.randint(120, 600),
                                         20, 0, 10, 7, 45,20,self.random_color(family),False,is_AbleToMove=False,is_Autotrophic=True)  # 初始体积为30,不会饿
            self.btn = QPushButton('珊瑚', self)
            self.btn.setGeometry(creature_bacteria.x, creature_bacteria.y, creature_bacteria.weight,
                                 creature_bacteria.weight)
            self.btn.setStyleSheet(f"QPushButton {{ background-color: #EEB4B4 }}")
            self.creature_list.append(creature_bacteria)
            self.creature_button_list.append(self.btn)
            self.btn.clicked.connect(lambda :self.broadcast('发光珊瑚',creature_bacteria.speed,creature_bacteria.age,creature_bacteria.weight,creature_bacteria.energy_upper_limit,creature_bacteria.family,creature_bacteria.energy_lose))
            self.btn.show()
            self.mutant-=0
    #报告状态
    def broadcast(self,type,speed,age,weight,energy_upper_limit,family,energy_lose):
        self.textBrowser.append(f'【名称：{type}\n年龄：{age}\n体型：{weight}\n能量上限：{energy_upper_limit}\n速度：{speed}\n种族：{family}\n能耗：{energy_lose}】')

    def creature_state_update(self):
        shangxia = False
        zuoyou = True
        for btn, creature_item in zip(self.creature_button_list[:], self.creature_list[:]):
            try:
                # 死亡状态处理
                if creature_item.state == 'dead' or creature_item.state == 'already_dead':
                    if creature_item.state == 'already_dead':
                        if random.randint(0,300) == 0 :
                            btn.hide()
                        continue  # 如果生物已经生成过尸体，跳过

                    # 处理死亡逻辑
                    btn.setStyleSheet("QPushButton { background-color: white; border-radius: 0; }")
                    btn.setText('骸')
                    #btn.hide()  # 隐藏死亡细菌按钮
                    self.textBrowser.append(f'【{creature_item.id}死了,享年{creature_item.age}岁，体型{creature_item.weight}】')
                    dead_body = Substance(f'原始虫的尸体', creature_item.energy_upper_limit, creature_item.weight, 0,
                                          creature_item.x, creature_item.y)
                    dead_btn = QPushButton(f'尸', self)
                    dead_btn.setGeometry(dead_body.x, dead_body.y, dead_body.weight, dead_body.weight)
                    dead_btn.setStyleSheet("QPushButton { background-color: brown; }")

                    # 添加尸体到物质列表中
                    self.substance_list.append(dead_body)
                    self.substance_button_list.append(dead_btn)
                    dead_btn.show()
                    creature_item.state = 'already_dead'
                    creature_item.energy = -100  # 确保不会再次触发死亡逻辑
                    continue

                # 正常状态细菌运动逻辑
                if creature_item.state == 'normal':
                    if creature_item.is_AbleToMove == True:
                        move = random.randint(-1, 1) * creature_item.speed
                        if random.randint(0,1) == 0 :
                            creature_item.x += random.randint(-2, 2) * creature_item.speed
                            shangxia = False
                            zuoyou = True
                        else:
                            creature_item.y += random.randint(-2, 2) * creature_item.speed
                            shangxia = True
                            zuoyou = False
                        creature_item.x = max(0, min(650, creature_item.x))  # 边界检查
                        creature_item.y = max(120, min(600, creature_item.y))

                elif creature_item.state == 'hungry':
                    if creature_item.is_predator:
                        btn.setText("鱼")
                        target_creature = None
                        closest_distance = float('inf')

                        # 捕食者寻找其他细菌
                        for other_creature in self.creature_list:
                            if (other_creature != creature_item and  # 确保不是自己
                                    other_creature.state != 'dead' and  # 确保目标细菌未死亡
                                    other_creature.family != creature_item.family and  # 不同种族
                                    other_creature.weight < creature_item.weight - 10):  # 体型要求
                                distance = math.sqrt(
                                    (other_creature.x - creature_item.x) ** 2 + (
                                            other_creature.y - creature_item.y) ** 2)
                                if distance < closest_distance:
                                    closest_distance = distance
                                    target_creature = other_creature

                        # 如果找到目标细菌，追逐并捕食
                        if target_creature:
                            #self.textBrowser.append(f'捕食者 {creature_item.id} 正在追逐 {target_creature.id}。')

                            # 移动捕食者
                            if creature_item.x > target_creature.x:
                                creature_item.x -= creature_item.speed * 2
                                shangxia = False
                                zuoyou = True
                            if creature_item.x < target_creature.x:
                                shangxia = False
                                zuoyou = True
                                creature_item.x += creature_item.speed * 2
                            if creature_item.y > target_creature.y:
                                shangxia = True
                                zuoyou = False
                                creature_item.y -= creature_item.speed * 2
                            if creature_item.y < target_creature.y:
                                shangxia = True
                                zuoyou = False
                                creature_item.y += creature_item.speed * 2

                            # 检查是否碰撞，捕食细菌
                            if self.is_collision(creature_item, target_creature):
                                creature_item.energy += target_creature.energy_upper_limit
                                target_creature.state = 'already_dead'
                                target_creature.energy = -100  # 确保目标细菌死亡
                                self.textBrowser.append(f'捕食者 {btn.text()} 捕食了生物 {target_creature.id}。')
                                self.mutant += 3
                                btn.setStyleSheet(f"QPushButton {{ background-color: {creature_item.color} }}")
                                creature_item.state = 'normal'  # 捕食成功，捕食者状态恢复为正常
                                ####################
                                fun = random.randint(0, 12)
                                if fun == 1 or fun == 5:
                                    creature_item.weight += random.randint(4, 8)  # 增加体型
                                    self.textBrowser.append(f'生物 {btn.text()} 吃了{target_creature.id}，恢复能量并【长大】。')
                                    self.mutant += 2
                                elif fun == 2:
                                    creature_item.speed += random.randint(4, 8)  # 增加速度
                                    self.textBrowser.append(f'生物 {btn.text()} 吃了{target_creature.id}，获得了【更快的速度】。')
                                    self.mutant += 2
                                elif fun == 3 or fun == 9:
                                    creature_item.energy_upper_limit += random.randint(4, 8)  # 增加耐饿
                                    self.textBrowser.append(f'生物 {btn.text()} 吃了{target_creature.id}，变得更加【有营养】。')
                                    self.mutant += 2
                                elif fun == 4:
                                    # 分裂逻辑
                                    if creature_item.is_predator == False:
                                        self.creature_split(creature_item)
                                        self.textBrowser.append(f'{creature_item.id} 完成分裂，生成新的细菌。')
                                        self.mutant += 6
                                elif fun == 6:
                                    if creature_item.is_predator == False:
                                        if random.randint(0, 3) == 1:
                                            creature_item.is_predator = True
                                            creature_item.weight += 10  # 增加体型
                                            creature_item.speed += 10  #
                                            self.textBrowser.append(f'生物 {btn.text()} 吃了{target_creature.id}，变成了捕食者！')
                                            btn.setText("鱼")  # 确保按钮显示“捕”
                                    else:
                                        if random.randint(0, 3) == 2:
                                            self.textBrowser.append(f'生物 {btn.text()} 吃了{target_creature.id}，捕食的欲望更加强烈了！')
                                            creature_item.weight += 10  # 增加体型
                                            creature_item.speed += 10  #
                                            self.mutant += 20
                                elif fun == 7 or fun == 8:
                                    creature_item.energy_lose = creature_item.energy_lose * 0.9
                                    self.textBrowser.append(f'生物 {btn.text()} 吃了{target_creature.id}，变得更加【耐饿】。')
                                    self.mutant += 2
                                else:
                                    self.textBrowser.append(f'生物 {btn.text()} 吃了{target_creature.id}，并未产生变化。')
                                ####################
                                # 隐藏被捕食的细菌按钮
                                index = self.creature_list.index(target_creature)
                                self.creature_button_list[index].hide()
                        if creature_item.is_productor:
                            print(1)
                        else:
                            # 如果没有可捕食的细菌，则寻找普通食物
                            self.find_and_eat_food(creature_item, btn)

                    else:
                        # 普通细菌逻辑
                        self.find_and_eat_food(creature_item, btn)

                # 更新细菌的按钮位置和形状
                if creature_item.is_AbleToMove:
                    if shangxia == True :
                        btn.setGeometry(creature_item.x, creature_item.y, creature_item.weight*0.6, creature_item.weight)
                    else:
                        btn.setGeometry(creature_item.x, creature_item.y, creature_item.weight, creature_item.weight*0.6)
                else:
                    btn.setGeometry(creature_item.x, creature_item.y, creature_item.weight, creature_item.weight)
                btn.raise_()

            except Exception as e:
                self.textBrowser.append(f'错误发生在 {creature_item.id} 的状态更新中: {str(e)}')

    # 碰撞检测
    # 碰撞检测，判断细菌与食物之间的距离是否小于两者的半径之和
    def is_collision(self, creature_item, target):
        # 计算细菌和食物的中心点距离
        distance = math.sqrt((creature_item.x - target.x) ** 2 + (creature_item.y - target.y) ** 2)

        # 碰撞半径：细菌体积的一半加上物质体积的一半
        collision_radius = (creature_item.weight / 2) + (target.weight / 2)

        # 如果距离小于碰撞半径，则视为碰撞
        return distance < collision_radius

    # 更新生物食物与水
    def creature_hungry_update(self):

        if len(self.creature_list) != 0:
            for i in self.creature_list:
                if i.is_Autotrophic == False:
                    if random.randint(0, 5) == 0:
                        i.energy -= i.energy_lose
                    if (i.energy < i.energy_upper_limit/3) and (i.energy > 0):
                        i.state = 'hungry'
                        self.creature_button_list[self.creature_list.index(i)].setStyleSheet(
                            "QPushButton { background-color: red; }")
                    if (i.energy <= 0)and(i.energy>-100):
                        i.state = 'dead'  # 设置死亡状态
                    if i.energy <= -100 :
                        i.state = 'already_dead'
                else:
                    if i.id == '蓝藻':
                        if i.state != 'already_dead' and 'dead':
                            if random.randint(0,5) == 0:
                                self.sun -= 5
                            self.creature_button_list[self.creature_list.index(i)].setStyleSheet(
                                "QPushButton { background-color: #BBFFFF; }")
                            if self.sun > 0:
                                if random.randint(0,50) == 6:
                                    self.set_substance_Glycogen(random.randint(i.x-50,i.x+50),random.randint(i.y-50,i.y+50),i.weight)
                                    self.creature_button_list[self.creature_list.index(i)].setStyleSheet(
                                        "QPushButton { background-color: #20B2AA; }")
                            else:
                                if i.state != 'already_dead' and 'dead':
                                    if random.randint(0,30) == 0:
                                        i.state = 'dead'
                                        self.textBrowser.append(f'你的阳光不足！植物开始大面积死亡！')

                    elif i.id == '发光珊瑚':
                        self.creature_button_list[self.creature_list.index(i)].setStyleSheet(
                            "QPushButton { background-color: #EEB4B4; }")
                        if random.randint(0,100) == 6:
                            number = random.randint(50,80)
                            self.sun += number
                            self.textBrowser.append(f'【发光珊瑚产生了{number}点阳光】')
                            self.creature_button_list[self.creature_list.index(i)].setStyleSheet(
                                "QPushButton { background-color: #CD5555; }")


                i.age+=1
    #觅食逻辑
    def find_and_eat_food(self, creature_item, btn):
        # 细菌或捕食者寻找最近的食物
        x, y = creature_item.x, creature_item.y
        target = None
        closest_distance = float('inf')

        for substance_item in self.substance_list:
            if substance_item.weight > 10:  # 食物质量足够
                distance = math.sqrt((substance_item.x - x) ** 2 + (substance_item.y - y) ** 2)
                if distance < closest_distance:
                    closest_distance = distance
                    target = substance_item

        # 如果找到食物，移动向目标
        if target:
            if creature_item.x > target.x:
                creature_item.x -= creature_item.speed * 2
            if creature_item.x < target.x:
                creature_item.x += creature_item.speed * 2
            if creature_item.y > target.y:
                creature_item.y -= creature_item.speed * 2
            if creature_item.y < target.y:
                creature_item.y += creature_item.speed * 2

            # 如果碰撞到食物，恢复能量并执行随机逻辑
            if self.is_collision(creature_item, target):
                creature_item.state = 'normal'
                while creature_item.energy <= creature_item.energy_upper_limit and target.weight > 0:
                    creature_item.energy += target.power
                    target.weight -= target.power
                self.textBrowser.append(f'生物 {btn.text()} 吃了{target.type}，能量增加了 {target.power}。')
                #恢复颜色
                btn.setStyleSheet(f"QPushButton {{ background-color: {creature_item.color} }}")

                # 随机选择一个变化：长大、速度提升、耐饿提升、分裂等
                self.random_mutation(creature_item, btn, target)
    #突变逻辑
    def random_mutation(self, creature_item, btn, target):
        # 随机选择一个变化
        fun = random.randint(0, 12)
        if fun == 1 or fun == 5:
            creature_item.weight += random.randint(4, 8)  # 增加体型
            self.textBrowser.append(f'生物 {btn.text()} 吃了{target.type}，恢复能量并【长大】。')
            self.mutant+=1
        elif fun == 2:
            creature_item.speed += random.randint(4, 8)  # 增加速度
            self.textBrowser.append(f'生物 {btn.text()} 吃了{target.type}，获得了【更快的速度】。')
            self.mutant += 1
        elif fun == 3 or fun == 9:
            creature_item.energy_upper_limit += random.randint(4, 8)  # 增加耐饿
            self.textBrowser.append(f'生物 {btn.text()} 吃了{target.type}，变得更加【有营养】。')
            self.mutant += 1
        elif fun == 4 :
            # 分裂逻辑
            if creature_item.is_predator == False:
                self.creature_split(creature_item)
                self.textBrowser.append(f'{creature_item.id} 完成分裂，生成新的细菌。')
                self.mutant += 2
        elif fun == 6:
            if creature_item.is_predator == False:
                if random.randint(0,3) == 1:
                    creature_item.is_predator = True
                    creature_item.weight += 10  # 增加体型
                    creature_item.speed += 10  #
                    self.textBrowser.append(f'生物 {btn.text()} 吃了{target.type}，变成了捕食者！')
                    self.pushButton_4.setEnabled(True)
                    if self.killer_fish == False:
                        self.textBrowser.append(f'\n\n\n\n\n\n\n解锁了新的生物！\n\n\n\n\n\n\n')
                        self.killer_fish = True
                    btn.setText("鱼")  # 确保按钮显示“捕”
                    self.mutant += 3
            else:
                if random.randint(0, 3) == 2:
                    self.textBrowser.append(f'生物 {btn.text()} 吃了{target.type}，捕食的欲望更加强烈了！')
                    creature_item.weight += 10  # 增加体型
                    creature_item.speed += 10  #
                    self.mutant += 20
        elif fun == 7 or fun ==8:
            creature_item.energy_lose = creature_item.energy_lose * 0.9
            self.textBrowser.append(f'生物 {btn.text()} 吃了{target.type}，变得更加【耐饿】。')
            self.mutant += 1
        else:
            self.textBrowser.append(f'生物 {btn.text()} 吃了{target.type}，并未产生变化。')

    def creature_split(self, creature_item):
        """处理细菌分裂的逻辑"""
        # 分裂条件：能量超过上限的 80%
        if (creature_item.weight>=40):
            self.textBrowser.append(f'{creature_item.id} 满足分裂条件，正在分裂。')

            # 生成新的细菌（子细菌），传递所有必要参数
            new_creature = Creature(
                id=f'{creature_item.id}之子',  # 给新细菌一个唯一的ID
                family=creature_item.family,
                water=creature_item.water,  # 假设水分属性也需要继承
                nutrient=creature_item.nutrient,  # 假设营养属性也需要继承
                weight=creature_item.weight * 0.7,  # 重量减半
                energy=creature_item.energy * 0.7,  # 能量减半
                speed=creature_item.speed,  # 保持速度一致
                x=creature_item.x + random.randint(-10, 10),  # 在母细菌附近生成
                y=creature_item.y + random.randint(-10, 10),  # 在母细菌附近生成
                is_predator=creature_item.is_predator,  # 保持捕食者属性一致
                energy_upper_limit=creature_item.energy_upper_limit,
                state='normal',  # 新细菌初始状态为正常
                age=0,  # 新细菌的初始年龄为 0
                mass=creature_item.mass * 0.7,  # 质量减半
                color=creature_item.color  # 继承母细菌的颜色
            )

            # 母细菌的能量和重量减半
            creature_item.energy *= 0.5
            creature_item.weight *= 0.5

            # 为新生的细菌创建按钮并更新列表
            new_creature_btn = QPushButton(f'虫', self)
            new_creature_btn.setGeometry(new_creature.x, new_creature.y, new_creature.weight, new_creature.weight)
            new_creature_btn.setStyleSheet(
                f"QPushButton {{ background-color: {new_creature.color}; border-radius: 0px; }}")

            self.creature_list.append(new_creature)
            self.creature_button_list.append(new_creature_btn)
            new_creature_btn.show()
            self.btn.clicked.connect(
                lambda: self.broadcast(f'{new_creature.id}', new_creature.speed, new_creature.age, new_creature.weight,
                                       new_creature.energy_upper_limit, new_creature.family,
                                       new_creature.energy_lose))
            self.textBrowser.append(f'{creature_item.id} 完成分裂，生成新的细菌 {new_creature.id}。')

    # 随机颜色
    def random_color(self,family):
        if family == 0:
            color = "#B0C4DE"
        elif family == 1:
            color = "#698B22"
        elif family == 2:
            color = "#CD950C"
        elif family == 3:
            color = "#DA70D6"
        elif family == 4:
            color = "#EE7621"
        else:
            color = "#008B8B"
        return color

    # 每半秒触发一次计时器
    def tick(self):
        self.timer = QTimer()
        self.timer.setInterval(200)  # 1秒
        self.timer.timeout.connect(self.game_tick_Tread)
        self.timer.start()

    # 此线程里更新游戏一切内容
    def game_tick_Tread(self):
        if self.stop_sign:
            self.Natural_consumption_Thread.start()
            self.substance_shape_update_Thread.start()
            self.creature_update_Thread.start()
            self.creature_hungry_update_Thread.start()
            self.unlock()
            self.sign()
            fun = random.randint(0,10)
            if fun == 3:
                self.set_substance_water()
            if fun == 4:
                self.set_substance_organic()
            #if fun == 1:
                #self.set_creature_bacteria()


            self.label_4.setText(f'{self.mutant}')
            self.label_3.setText(f'{len(self.creature_list)}')
            self.label_9.setText(f'{self.sun}')
    def unlock(self):
        if self.CORAL == False:
            if self.mutant > 1000:
                self.textBrowser.append(f'\n\n\n\n\n\n\n解锁了新的生物！\n\n\n\n\n\n\n')
                self.CORAL = True
                self.pushButton_6.setEnabled(True)
        if self.Cyanobacteria == False:
            if self.sun > 300:
                self.textBrowser.append(f'\n\n\n\n\n\n\n解锁了新的生物！\n\n\n\n\n\n\n')
                self.Cyanobacteria = True
                self.pushButton_5.setEnabled(True)

    def sign(self):
        #按钮
        if self.killer_fish == False:
            self.pushButton_4.setToolTip(f'当原始虫第一次变异成凶猛捕食者时解锁')
        else:
            self.pushButton_4.setToolTip(f'一只凶猛的捕食者，试图吞下眼前一切可以放进嘴里的东西，消耗50点变异点数，该生物变异时获得的变异点数*2(这真的值得吗？)')
        if self.Cyanobacteria == False:
            self.pushButton_5.setToolTip(f'当首次获得300阳光时解锁')
        else:
            self.pushButton_5.setToolTip(f'一只无私的蓝细菌，随机产出美味的糖原供生物食用，不会饿死，但缺少阳光时会大面积死亡，消耗1000变异点数(记得打开你家的窗户)')
        if self.CORAL == False:
            self.pushButton_6.setToolTip(f'当首次获得1000变异点数时解锁')
        else:
            self.pushButton_6.setToolTip(f'一只和平的自养生物，为你的小生物带来阳光，不会饿死，消耗400变异点数（有谁会喜欢打打杀杀呢！）')

    def stop(self):
        if self.stop_sign:
            self.stop_sign = False
            self.textBrowser.append('【游戏已暂停】')
        else:
            self.stop_sign = True

            self.textBrowser.append('【游戏继续】')





class Substance:
    def __init__(self, type, power,weight, size, x, y,is_costAble=True):
        self.type = type
        self.power = power
        self.weight = weight
        self.size = size
        self.x = x
        self.y = y
        self.is_costAble = is_costAble


class Creature:
    def __init__(self, id, speed, water, nutrient, state, x, y, energy, age, mass, family, weight, energy_upper_limit, color, is_predator=False,energy_lose=2,is_productor=False,is_AbleToMove=True,is_Autotrophic = False,step = 3):
        self.id = id
        self.speed = speed
        self.water = water
        self.nutrient = nutrient
        self.state = state
        self.x = x
        self.y = y
        self.energy = energy
        self.age = age
        self.mass = mass
        self.family = family
        self.weight = weight
        self.energy_upper_limit = energy_upper_limit
        self.color = color
        self.is_predator = is_predator
        self.has_eaten = False  # 添加一个标志来追踪捕食状态
        self.energy_lose = energy_lose
        self.is_productor = is_productor
        self.is_AbleToMove = is_AbleToMove
        self.is_Autotrophic = is_Autotrophic
        self.step = step



if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyWindow()
    window.show()
    sys.exit(app.exec_())
