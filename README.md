# The Legend of Zelda: Echoes of Wisdom українською

[![Build](https://github.com/yunake/echoes-of-wisdom-uk/actions/workflows/build.yml/badge.svg)](https://github.com/yunake/echoes-of-wisdom-uk/actions/workflows/build.yml)
**[Тестова версія з перекладом сюжету](full/README.md)** · [Завантажити переклад і програму для збірки](https://github.com/yunake/echoes-of-wisdom-uk/releases/download/v0.2.0-beta.1/Ukrainian-Source.zip)

## Стабільна версія інтерфейсу

[**Завантажити Ukrainian.zip**](https://github.com/yunake/echoes-of-wisdom-uk/releases/latest/download/Ukrainian.zip) · [Усі випуски](https://github.com/yunake/echoes-of-wisdom-uk/releases)

Неофіційний український переклад інтерфейсу. У версії 0.1.0 перекладено 72 рядки у п’яти файлах, зокрема підказку на титульному екрані, вибір збереження, кнопки та частину системних повідомлень. Сюжетні діалоги й назви локацій залишаються англійською.

## Встановлення в Peanuts Native для Linux

1. Завантажте **Ukrainian.zip** за посиланням вище. Архіви *Source code* містять вихідні файли проєкту.
2. Закрийте гру. У меню **Mods** для Echoes of Wisdom імпортуйте ZIP та увімкніть **Ukrainian**.
3. Виберіть мову **English (US)**. Вимкніть інші моди, що змінюють ті самі файли.
4. Запустіть гру. На титульному екрані має з’явитися «Натисніть будь-яку кнопку».

Для ручного встановлення розпакуйте ZIP у
`~/.local/share/peanuts-native/mods/01008CF01BAAC000/`.
Перевірте, що всередині є `Ukrainian/romfs/regionUS/USen/message/ui/Title.msbt`.
Щоб повернути англійський інтерфейс, вимкніть мод і перезапустіть гру.

Перевірено на AYN Thor у Peanuts Native для Linux з оновленням v196608. На інших платформах не перевіряли. Мод не містить гри, ключів чи збережень.

## Build and contribute

This is a partial US English UI replacement. Use Python 3.10 or newer. No additional packages or game dump are needed to build.

```sh
python3 -m unittest -v
python3 build.py
```

The output is `dist/Ukrainian.zip` and a SHA-256 checksum. Edit the Ukrainian values in [translations](translations), keeping the label keys and intentional line breaks. The [layout](layout) files preserve MSBT section metadata, message order and unchanged entries including control codes. The builder regenerates UTF-8 text offsets, sizes and alignment. Do not add raw control codes to translations.

Please include the screen, game update and a suggested translation in bug reports. Location names are excluded because translated names appeared blank on the save picker.

Pull requests and pushes to main run tests and package an artifact. Maintainers publish a release by pushing a version tag such as `v0.1.0` on a tested commit. The release job uses the artifact from that same run.

Unofficial fan project. Not affiliated with or endorsed by Nintendo. Game content and trademarks belong to their respective owners.
