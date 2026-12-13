import hero
def render(name,**kw):
    for k,v in kw.items(): setattr(hero,k,v)
    expr=kw.get('EXPR','neutral')
    open(name+'.svg','w').write(hero.svg(expr))
render('A_original_look')
render('B_tan_brown_eyes',SKIN='#ecb07e',SKIN_SH='#d9935f',IRIS='#4a2a22',HOOD=True,EXPR='smirk')
