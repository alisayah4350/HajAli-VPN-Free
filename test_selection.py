import update as u
old=[(i,) for i in range(7)]
passed=[(70+i,a) for i,a in enumerate(old)]
assert not u.select(passed[:-1],old)
assert not u.select(passed[:-1]+[passed[0]],old)
assert u.select(passed+[(72,(8,))],old)[-1][1]==(0,)
assert u.select(passed[:-1]+[(85,(8,))],old)[0][1]==(8,)
assert sum(a in old for _,a in u.select(passed+[(90,(i,)) for i in range(7,12)],old))==5
assert u.quality([[1,1,1,1]]*3)>u.quality([[1,1,1,1],None,[1,1,1,1]])
assert u.quality([[1,1,1,1]]*3)>u.quality([[1,1,1,1]]*2+[[2,2,2,2]])
print('selection checks OK')
