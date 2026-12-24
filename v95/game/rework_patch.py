rep('if __name__ == "__main__":', open("rework_code.py", encoding="utf-8").read() + '\nif __name__ == "__main__":')
# 평타는 어떤 상태의 상대에게도 항상 나간다 (통치자 등)
rep('Player.fire = _ai3d_fire\n', '# 평타 보류 끔 (항상 자동 발사)\n')
