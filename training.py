# возвращает позиции символов, которые отличаются от образца
def find_mistakes(sample, typed_text):
    mistakes = []
    for position, character in enumerate(typed_text):
        if position >= len(sample) or character != sample[position]:
            mistakes.append(position)
    return mistakes
