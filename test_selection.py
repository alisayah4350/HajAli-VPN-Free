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
# Route priorities never bypass the successful candidate pool.
real=[u.decode(l) for l in u.base64.b64decode(open('sub.txt','rb').read()).decode().splitlines()]
assert len(real)==len({a[0] for a in real})==7
ranked=[(70+i,a) for i,a in enumerate(real)]
priority=[u.identity(real[0])]
assert u.select(ranked,real,priority)[0][1]==real[0]
assert not u.select(ranked,real,priority,priority)
for name,expected in [('sub',real),('primary',real[:1]),('backup',real[1:2])]:
    b=u.Path(name+'.txt').read_bytes()
    assert [u.decode(l) for l in u.base64.b64decode(b,validate=True).decode().splitlines()]==expected
assert u.preserves_routes(ranked,real)
assert not u.preserves_routes(ranked[1:],real)
assert u.preserves_routes(ranked,[])
