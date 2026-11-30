# W11 多步备课智能体（Plan-then-Execute）
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import weekpath  # noqa: E402

weekpath.load_env()

from llm import LLM  # noqa: E402
from rag_qa import retrieve  # noqa: E402

llm = LLM()


def planner_agent(lesson="愚公移山", prefer="local", auto_confirm=True):
    print(f"--- 开始为《{lesson}》备课 ---")
    
    # 1. 先出计划
    PLAN_PROMPT = "把《%s》的备课拆成4个有序步骤：定教学要点/写教学目标/出教案框架/配3道练习。只输出步骤列表。" % lesson
    plan = llm.ask(PLAN_PROMPT, prefer=prefer)
    
    # 解析计划，过滤空行
    steps = [s.strip(" 0123456789.、") for s in plan.splitlines() if s.strip()]
    
    print("\n=== 生成的计划 ===")
    for i, step in enumerate(steps):
        print(f"{i+1}. {step}")
        
    # 2. 计划审阅（老师要求的）
    if not auto_confirm:
        confirm = input("\n[计划审阅] 是否按此计划执行？(y/n): ")
        if confirm.lower() != 'y':
            print("已取消执行。")
            return

    # 3. 按步执行（修改了这里，去掉了未定义的 retriever）
    print("\n=== 开始检索知识库 ===")
    ctx = retrieve(lesson) 
    
    outputs = []
    for step in steps:
        print(f"\n--- 执行步骤：{step} ---")
        out = llm.ask("资料：\n%s\n\n按步骤执行：%s" % (ctx, step), prefer=prefer)
        outputs.append(f"【{step}】\n{out}")
        if not auto_confirm:
            print(f"[待人工确认] {out}")

    # 4. 整理成一页备课单
    result_doc = f"# 《{lesson}》备课单\n\n" + "\n\n".join(outputs)
    with open("备课单.md", "w", encoding="utf-8") as f:
        f.write(result_doc)
    print("\n✅ 备课完成！已保存为 备课单.md")


if __name__ == "__main__":
    # auto_confirm=False 表示开启手动确认，运行时会让你输入 y 确认
    planner_agent(prefer="api", auto_confirm=False)