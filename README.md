# APEX_F RISC-V 64bit CPU

![License](https://img.shields.io/badge/license-MIT-blue)
![Status](https://img.shields.io/badge/status-in%20development-orange)

APEX_Fは、前身となるAPEXシリーズのRISC-V CPUをもとに、Tang Console 138Kへの実装を目的として開発している64bit RISC-V CPUです。

## 概要

本プロジェクトは、APEXシリーズで研究・検討したCPUアーキテクチャを参考に、FPGA上で動作する高性能なRISC-V CPUを開発することを目的としています。

APEXシリーズの一つであるAPEX_X16は16命令同時発行を可能としており、Verilatorでのシミュレーション上で**14.904CoreMark/MHz**を達成しました。


APEX_Fでは、既存の設計(APEX_X16)をそのまま移植するのではなく、FPGAの特性や回路規模、タイミング制約を考慮した設計を行います。

RV64GC_Zba_Zbb_Zicondへの対応を目指します。

## 対応・予定の命令セット

| 拡張 | 概要 |
| --- | --- |
| RV64I | 64bit基本整数命令 |
| M | 整数乗除算命令 |
| A | アトミックメモリ操作命令 |
| F | 単精度浮動小数点演算命令 |
| D | 倍精度浮動小数点演算命令 |
| C | 16bit圧縮命令 |
| Zicsr | CSR操作命令 |
| Zifencei | 命令フェッチ同期命令 |
| Zba | アドレス計算命令 |
| Zbb | 基本ビット操作命令 |
| Zicond | 条件付き整数演算命令 |

現時点ではRV64Iに対応し、その他の拡張は今後の対応予定です。

## 開発環境

| 項目 | 使用環境 |
| --- | --- |
| HDL | Veryl |
| FPGAボード | Sipeed Tang Console 138K |
| FPGA | Gowin GW5AST-138K |
| シミュレーション | Veryl Simulator / Verilator |
| 論理合成・配置配線 | Gowin EDA |
| 開発環境 | Ubuntu 24.04 / WSL2 |
| エディタ | Visual Studio Code |

## 開発方針

- コードの可読性・保守性を重視する
- 機能単位でモジュールを分離する
- 段階的な実装と動作検証を行う
- FPGAの回路使用率と動作周波数を考慮する
- APEXシリーズで得られた研究成果を活用する
- 独自のCPUアーキテクチャや高速化手法を研究・検討する

## 開発状況
現段階での開発予定です。

順次必要だと思う機能を追加していきます。

- [x] RV64I 5段パイプライン・インオーダーCPU
- [ ] キャッシュの実装
- [ ] 分岐予測の実装
- [ ] スーパースカラ化
- [ ] アウトオブオーダー化
- [ ] RV64M拡張への対応
- [ ] RV64A拡張への対応
- [ ] RV64F・D拡張への対応
- [ ] RV64C拡張への対応
- [ ] Zicsr・Zifencei拡張への対応
- [ ] Zba・Zbb拡張への対応
- [ ] Zicond拡張への対応

## ライセンス

本プロジェクトはMITライセンスの下で公開されています。
詳細は [LICENSE](LICENSE) を参照してください。
