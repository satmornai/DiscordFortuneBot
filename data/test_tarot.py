from data.tarot_engine import draw_tarot_cards


# 測試抽取五張牌
results = draw_tarot_cards(5)

print("========== Fortune Oracle ==========")
print("本次抽牌數量：", len(results))
print()

for index, card in enumerate(results, start=1):

    print(f"第 {index} 張：{card['name']}")
    print(f"英文名稱：{card['english']}")
    print(f"牌面方向：{card['position']}")
    print(f"牌義：{card['meaning']}")
    print("-----------------------------------")
