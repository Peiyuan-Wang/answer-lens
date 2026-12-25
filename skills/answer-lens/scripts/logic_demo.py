"""Self-contained, synthetic examples of deciding what to show together."""
import argparse
from pathlib import Path
import subprocess
import sys
from render import build


def cinema():
    rows=[["出行方式","能否准时","四人车费","入场时间","总用时（含取票）"]]
    for wait in (0,8):
        for route,fare,travel in (("坐地铁",64,25),("打车",80,18)):
            t=travel+wait
            delta=30-t
            outcome=("提前 " if delta>=0 else "迟到 ")+str(abs(delta))+" 分钟"
            if (wait==0 and travel==25) or (wait==8 and travel==18):
                outcome="**"+outcome+"**"
            duration = f"{travel} + {wait} = {t} 分钟" if wait else f"{t} 分钟"
            rows.append([route,outcome,f"{fare} 元",f"20:{t:02}",duration])
    return dict(structure="board",topic="出行决策　/　假设行程",title="四个人去看电影，怎样准时到场又省钱？",
        answer="不用取票，**选地铁**。取票要 8 分钟，**选打车**。",
        why="20:00 出发，电影 20:30 开场。四人坐地铁比打车省 16 元，取票时间却只有 5 分钟。打车则有 12 分钟。",
        board=[dict(type="matrix",title="取票会让哪种走法来不及？",items=rows,
                    groups=[["凭电子电影票直接入场",2],["到影院后花 8 分钟取票",2]],
                    caption="步行和检票已计入基础用时。现场取票时，坐地铁要到 20:33 才能入场，打车能在 20:26 入场。"),
               dict(type="flow",title="如果取票要排队，多久就该换方案？",
                    items=[["先算还剩几分钟取票","离开场还有 30 分钟。扣掉路程和检票，地铁剩 5 分钟，打车剩 12 分钟。"],
                           ["排除会迟到的方案","取票超过 5 分钟，坐地铁就会迟到。超过 12 分钟，打车也来不及。"],
                           ["都能赶上时再比价","取票不超过 5 分钟，两种方式都可行。坐地铁每人能少花 4 元。"]],
                    caption="这里把 20:30 整入场算作准时。如果想提前 3 分钟入座，两种方案可用于取票的时间就只剩 2 分钟和 9 分钟。")],
        body=[{"more":["地铁为什么每人能省 4 元？","打车总共 80 元，四个人平摊，每人 20 元。地铁票每张 16 元，差额是 4 元。"]}])


def inspection():
    return dict(structure="board",theme="paper",topic="机器学习　/　模型评估　/　假设批次",
        title="准确率都是 95%，哪套质检方案漏掉的次品更少？",
        answer="A 漏掉 5 件次品，**B 一件也没漏**。",
        why="同一批 100 件货里，95 件合格、5 件有缺陷。A 全部放行。B 拦下全部次品，也误拦了 5 件合格品。",
        board=[
           dict(type="matrix",title="两种方案错在哪里？",
                items=[["核对项", "方案 A", "方案 B", "统计范围或算法"],
                       ["漏检", "**5 件**", "**0 件**", "实际有缺陷，却被放行"],
                       ["误拦", "0 件", "5 件", "实际合格，却被拦下"],
                       ["[[准确率]]", "95 ÷ 100 = 95%", "(90 + 5) ÷ 100 = 95%", "判对的件数 ÷ 货物总件数"],
                       ["[[召回率]]", "0 ÷ 5 = 0%", "**5 ÷ 5 = 100%**", "拦下的次品数 ÷ 全部次品数"],
                       ["[[精确率]]", "分母为 0，无法计算", "5 ÷ 10 = 50%", "拦下的次品数 ÷ 拦下的总件数"],
                       ["需要复检", "0 件", "10 件", "所有被拦下的货物"],
                       ["当天查不完", "0 件", "**剩 4 件**", "当天最多查 6 件"]],
                groups=[["两种错误",2],["三个指标",3],["人工复检工作量",2]],
                caption="准确率把两种错误都算作判错，所以看不出错在哪里。若要尽量少漏次品，就先看漏检数，再核对复检能力。"),
           dict(type="mindmap",title="方案 B 的 100 件货最后去了哪里？",root="100 件货",
                items=[["放行 90 件",["90 件合格品","没有漏掉次品"]],["拦下 10 件",["5 件次品被检出","5 件合格品被误拦"]]],
                caption="复检员事先不知道被拦下的哪 5 件是次品，10 件都要检查。若要当天查完，还要安排人手检查剩下的 4 件。")],
        terms={"准确率":"全部货物中，机器判对的比例。","召回率":"全部次品中，被机器拦下的比例。","精确率":"被机器拦下的货物中，次品所占的比例。"},
        body=[{"more":["换一批货，B 还能保证零漏检吗？","不能。这 5 件次品都被检出，只能说明这一批的表现。要判断新批次，还得用独立样本核验。"]}])


def methods():
    return dict(structure="board",topic="回答透镜　/　讲解方法",title="讲一个概念，什么时候才需要举例？",
        answer="先看读者**卡在哪一步**。",
        why="同一个概念，读者可能只缺一个词义，也可能已经知道定义，却无法预测结果。两种情况需要的帮助不同。",
        board=[dict(type="matrix",title="从读者的问题选讲法",
            items=[["读者的疑问","还缺什么","怎么讲","何时讲清了"],
                   ["这个数是多少？","本题结果","**直接回答**","给出数值、单位和条件"],
                   ["这个词是什么意思？","一句定义","**直说或按需解释**","读者能读懂原句"],
                   ["两者差在哪？","共同的比较标准","**排在同一张表里**","一眼能看出分母或适用条件的区别"],
                   ["实际是哪一步？","定义和行为的联系","**原场景实践**","读者能指认行为、跟着算出结果"],
                   ["为什么会这样变化？","难以观察的中间机制","**先画出过程，仍难懂再类比**","回到原题能预测变化，也知道类比的边界"]],
            groups=[["直接给出缺少的信息",2],["让关系变得可见",1],["需要时才举例",2]],
            caption="熟悉程度不确定时先直说，把补充留在原处。去掉一个例子后若仍然清楚，就省掉它。"),
           dict(type="frame",title="两种例子各自解决什么问题？",
            items=[["实践让读者认出概念","沿用原情境。标出谁做了什么、哪条规则生效、结果怎样变化。"],
                   ["类比让读者看懂机制","借用更熟悉的情境。对齐对象和动作，检验条件改变后的结果，再指出两边的差异。"]],
            caption="类比能帮人理解，验证结论还得回到原问题，检查实际证据。")])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    dest=parser.parse_args().out
    dest.mkdir(parents=True,exist_ok=True)
    pages={dest/(f.__name__+'.html'):build(f()) for f in (cinema,inspection,methods)}
    for p,html in pages.items():
        if p.is_symlink() or (p.exists() and (not p.is_file() or p.read_text(encoding='utf8')!=html)):
            parser.error('同名文件已存在，请另选目录。')
    for p,html in pages.items():
        if not p.exists():
            with p.open('x',encoding='utf8') as out:
                out.write(html)
    return subprocess.call([sys.executable,'-B',str(Path(__file__).with_name('audit.py')),*pages])


if __name__=='__main__':
    sys.exit(main())
