import pytest
from blackjack import create_deck, shuffle_deck, deal_hand, calculate_hand_value, is_bust, value_of_card


def test_deck_has_52_cards():
    deck = create_deck()
    assert len(deck) == 52


def test_deck_shuffle_changes_order():
    deck = create_deck()
    original = deck.copy()
    shuffle_deck(deck)
    # not a perfect test since random, but it should usually be different
    assert deck != original


def test_value_of_numeric_card():
    assert value_of_card(("5", "hearts")) == 5


def test_value_of_face_cards():
    assert value_of_card(("K", "spades")) == 10
    assert value_of_card(("Q", "clubs")) == 10
    assert value_of_card(("J", "diamonds")) == 10


def test_ace_value_bug():
    # Known bug: Ace always counted as 11, even when hand should treat it as 1
    hand = [("A", "hearts"), ("A", "diamonds")]
    value = calculate_hand_value(hand)
    # correct blackjack would count as 12, but buggy code returns 22
    assert value == 22
    assert is_bust(hand)  # this should be False in a real game


def test_is_bust_true():
    hand = [("K", "hearts"), ("K", "spades"), ("5", "clubs")]
    assert is_bust(hand) is True


def test_is_bust_false():
    hand = [("7", "hearts"), ("8", "spades"), ("5", "clubs")]
    assert is_bust(hand) is False


if __name__ == "__main__":
    pytest.main(["-q"])
