"""
Game.board

Positions matrix:
   A   B   C   D   E   F   G   H
8 [11, 12, 13, 14, 15, 16, 17, 18] 8
7 [21, 22, 23, 24, 25, 26, 27, 28] 7
6 [31, 32, 33, 34, 35, 36, 37, 38] 6
5 [41, 42, 43, 44, 45, 46, 47, 48] 5
4 [51, 52, 53, 54, 55, 56, 57, 58] 4
3 [61, 62, 63, 64, 65, 66, 67, 68] 3
2 [71, 72, 73, 74, 75, 76, 77, 78] 2
1 [81, 82, 83, 84, 85, 86, 87, 88] 1
   A   B   C   D   E   F   G   H

Positions start from top-left corner due to pygame coordinate system.
"""

from typing import List
from .exceptions import InvalidPieceException, InvalidMoveException, BoardException
from pieces.factory import piece_factory
from pieces.piece import Piece
from pieces.color import Color, WHITE, BLACK
from pieces.move import Move
from logging import debug

START_POSITIONS = [
    # White pawns
    "wP71",
    "wP72",
    "wP73",
    "wP74",
    "wP75",
    "wP76",
    "wP77",
    "wP78",
    # White figures
    "wR81",
    "wN82",
    "wB83",
    "wQ84",
    "wK85",
    "wB86",
    "wN87",
    "wR88",
    # Black pawns
    "bP21",
    "bP22",
    "bP23",
    "bP24",
    "bP25",
    "bP26",
    "bP27",
    "bP28",
    # Black figures
    "bR11",
    "bN12",
    "bB13",
    "bQ14",
    "bK15",
    "bB16",
    "bN17",
    "bR18",
]


class Board:
    """Board is a main object containing info about the game"""

    field_names_x = {"A": 1, "B": 2, "C": 3, "D": 4, "E": 5, "F": 6, "G": 7, "H": 8}
    field_names_x_rev = {value: key for key, value in field_names_x.items()}

    def __init__(self):
        self._pieces: List[Piece] = []
        self._turn: int = 0

        self._white_check: bool = False  # for rooking block
        self._black_check: bool = False  # for rooking block

        for pos in START_POSITIONS:
            try:
                self._pieces.append(piece_factory(Color(pos[0]), pos[1], int(pos[2:4])))
            except ValueError:
                print(f"Warning: piece {pos} is not implemented yet")

    def make_turn(self, piece: Piece, move: Move):
        if piece not in self._pieces:
            raise InvalidPieceException()

        if move not in piece.get_available_moves(self._pieces, self._turn):
            raise InvalidMoveException()

        piece.move(move, self._pieces, self._turn)

        if move.beats is not None:
            self._beat_piece(piece, move)

        self._turn += 1

        self._is_check()

    def _beat_piece(self, piece: Piece, move: Move):
        for beaten_piece in self._pieces:
            if beaten_piece.get_pos() != move.beats:
                continue

            if beaten_piece is piece:
                continue

            if beaten_piece.get_color() == piece.get_color():
                raise InvalidPieceException("cant beat piece of same color")

            self._pieces.remove(beaten_piece)

    def _is_check(self) -> bool:
        white_king, black_king = self._get_kings()
        is_check = False

        for piece in self._pieces:
            for move in piece.get_available_moves(self._pieces, self._turn):
                if move.beats == white_king.get_pos():
                    self.white_check = True
                    is_check = True

                if move.beats == black_king.get_pos():
                    self.black_check = True
                    is_check = True

        if is_check:
            debug("check!")

        return is_check

    def _get_kings(self) -> tuple[Piece, Piece]:
        black_king: Piece | None = None
        white_king: Piece | None = None

        for piece in self._pieces:
            if piece.get_name() == "K":
                if piece.get_color() == BLACK:
                    black_king = piece
                elif piece.get_color() == WHITE:
                    white_king = piece
                else:
                    raise InvalidPieceException("piece is not black or white")

            if black_king is not None and white_king is not None:
                break

        if black_king is None:
            raise BoardException("Black king is not found")

        if white_king is None:
            raise BoardException("White king is not found")

        return (white_king, black_king)

    def get_pieces(self) -> list[Piece]:
        return self._pieces

    def get_turn(self) -> int:
        return self._turn
