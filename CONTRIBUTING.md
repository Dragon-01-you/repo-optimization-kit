# 参与贡献

## 提交前本地验证

```bash
pip install ruff
ruff check scripts/ --select F,E9
for s in positioning message voice launch metrics audit benchmark \
         render_svg make_terminal_gif crop_social_preview; do
  python3 "scripts/$s.py" --help > /dev/null
done
python3 scripts/positioning.py --lint examples/POSITIONING.xh.md
python3 scripts/message.py --lint examples/MESSAGE.xh.md
```

## 五条规矩

1. **一次 PR 一件事**——不要把「改脚本」和「改文档」混在一起
2. **新增判据必须能判错**——只写「应该怎样」的原则不收，要有可执行的检测
3. **不虚构**——示例里的数字必须能在仓库里复算
4. **脚本保持零依赖**（`render_svg` / 两个 Pillow 脚本除外）
5. **中文优先，英文同构**——中英文档的信息结构必须一致

## 欢迎的方向

- 新的可执行判据（尤其是能被推翻的）
- 真实的失败样本（高投入 0 star 的仓库，脱敏后）
- 非 Python 生态的等价脚本（Node / Go）

## 不要提交

- 真实密钥、真实端点、可识别的第三方仓库名
- 未经脱敏的审计产物（`REPO-AUDIT.md` 里含本地路径）
