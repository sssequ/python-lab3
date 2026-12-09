import random
from time import monotonic


WORD_COUNT = 25
TRAINING_SECONDS = 30
WORDS = (
    "август адрес арка атлас берег белка билет бочка ветер вечер весло весна "
    "город гроза двор дверь день доска дождь дорога дуб дым ёлка ёжик время "
    "завод заяц земля зима игла игра искра камень катер карта книга ковёр "
    "кольцо конь кошка краска кружка крыша куст лампа лента лес лето линия "
    "лодка луна лужа маяк море мост музыка мяч небо нить ночь облако озеро "
    "окно орех осень остров палка парк парус песок песня перо печка плита "
    "подарок поле полка почта птица пятно радио река робот ручей рыба рюкзак "
    "сахар свет свеча север село скала сказка слово снег сова солнце сосна "
    "спичка стакан стена стекло стол стул сумка суп театр текст тень ток "
    "точка трава тропа туман узор урок утро флаг фонарь фрукт цветок число "
    "шапка шарф школа шорох экран ягода язык"
).split()


# собирает одну строку из случайных слов
def generate_text():
    return " ".join(random.sample(WORDS, WORD_COUNT))


# возвращает позиции символов, которые отличаются от образца
def find_mistakes(sample, typed_text):
    mistakes = []
    for position, character in enumerate(typed_text):
        if position >= len(sample) or character != sample[position]:
            mistakes.append(position)
    return mistakes


# пропускает неизменившиеся начало и конец, чтобы не считать их повторно
def find_new_positions(previous_text, typed_text):
    start = 0
    previous_end = len(previous_text)
    new_end = len(typed_text)

    while start < min(previous_end, new_end) and previous_text[start] == typed_text[start]:
        start += 1
    while (
        previous_end > start and new_end > start
        and previous_text[previous_end - 1] == typed_text[new_end - 1]
    ):
        previous_end -= 1
        new_end -= 1

    return range(start, new_end)


class TrainingSession:
    def __init__(self, sample):
        self.sample = sample
        self.typed_text = ""
        self.started_at = None
        self.finished_at = None
        self.typed_count = 0
        self.correct_count = 0
        self.error_count = 0

    def finish_if_time_is_up(self, now):
        if self.started_at is not None and now - self.started_at >= TRAINING_SECONDS:
            self.finished_at = self.started_at + TRAINING_SECONDS
        return self.finished_at is not None

    # запоминает новые ошибки, даже если пользователь потом их исправит
    def update(self, typed_text):
        now = monotonic()
        if self.finish_if_time_is_up(now):
            return find_mistakes(self.sample, self.typed_text)

        if self.started_at is None and typed_text:
            self.started_at = now

        mistakes = find_mistakes(self.sample, typed_text)
        new_positions = find_new_positions(self.typed_text, typed_text)
        self.typed_count += len(new_positions)
        self.error_count += sum(1 for position in mistakes if position in new_positions)
        self.correct_count = len(typed_text) - len(mistakes)
        self.typed_text = typed_text

        return mistakes

    def get_stats(self):
        if self.started_at is None:
            return 0, 0, None, 0

        end_time = self.finished_at
        if end_time is None:
            end_time = monotonic()

        elapsed = TRAINING_SECONDS if self.finished_at is not None else end_time - self.started_at
        speed = round(self.correct_count * 60 / elapsed) if elapsed >= 1 else 0
        accuracy = round((self.typed_count - self.error_count) * 100 / self.typed_count)
        return elapsed, speed, accuracy, self.error_count
