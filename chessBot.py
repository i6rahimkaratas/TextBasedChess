import chess
import chess.engine
import os

STOCKFISH_YOLU = "/Users/macbook/Downloads/stockfish/stockfish-macos-m1-apple-silicon"

def tas_adi_turkce(piece_symbol):
    semboller = {
        'P': 'Piyon', 'N': 'At', 'B': 'Fil',
        'R': 'Kale', 'Q': 'Vezir', 'K': 'Şah'
    }
    return semboller.get(piece_symbol.upper(), 'Bilinmeyen Taş')

def hamleyi_acikla(board, move):
    if board.is_castling(move):
        if move.to_square > move.from_square:
            return "Bot kısa rok (O-O) yaptı."
        else:
            return "Bot uzun rok (O-O-O) yaptı."

    from_square = chess.square_name(move.from_square)
    to_square = chess.square_name(move.to_square)
    moving_piece = board.piece_at(move.from_square)
    if not moving_piece:
        return f"Hata: {from_square} karesi boş."
    tas_adi = tas_adi_turkce(moving_piece.symbol())
    aciklama = f"Bot, {tas_adi} taşını {from_square} karesinden {to_square} karesine oynadı."
    if board.is_capture(move):
        if board.is_en_passant(move):
            captured_piece_name = "Piyon"
        else:
            captured_piece = board.piece_at(move.to_square)
            if captured_piece:
                captured_piece_name = tas_adi_turkce(captured_piece.symbol())
            else:
                captured_piece_name = "Piyon"
        aciklama += f" ve rakip {captured_piece_name} taşını aldı."
    return aciklama

def main():
    if STOCKFISH_YOLU == "LÜTFEN_STOCKFISH_YOLUNU_BURAYA_YAPIŞTIRIN" or not os.path.exists(STOCKFISH_YOLU):
        print("HATA: Lütfen koddaki 'STOCKFISH_YOLU' değişkenini güncelleyin.")
        print(f"Belirtilen yol '{STOCKFISH_YOLU}' bulunamadı.")
        return

    try:
        engine = chess.engine.SimpleEngine.popen_uci(STOCKFISH_YOLU)
    except Exception as e:
        print(f"Stockfish motoru başlatılırken bir hata oluştu: {e}")
        print("Lütfen belirttiğiniz yolun doğru olduğundan emin olun.")
        return

    board = chess.Board()
    oyuncu_rengi = chess.WHITE

    print("Satranç Botuna Hoş Geldiniz!")
    print("Hamlelerinizi 'piyon e4', 'at f3' veya sadece 'e4', 'Nf3' gibi yazabilirsiniz.")
    print("Rok için 'kısa rok' (veya O-O) ve 'uzun rok' (veya O-O-O) yazabilirsiniz.")
    print("Siz Beyaz taşlarla oynuyorsunuz. Oyun başlıyor...")

    while not board.is_game_over():
        print("\n" + "="*20)
        print(board.unicode(invert_color=False))
        print("="*20)

        if board.turn == oyuncu_rengi:
            hamle_str = input("Hamleniz: ").strip()
            if "kısa rok" in hamle_str.lower() or "o-o" in hamle_str.lower():
                hamle_str = "O-O"
            elif "uzun rok" in hamle_str.lower() or "o-o-o" in hamle_str.lower():
                hamle_str = "O-O-O"
            else:
                parcalar = hamle_str.split()
                if len(parcalar) > 0:
                    hamle_str = parcalar[-1]
            try:
                move = board.parse_san(hamle_str)
                board.push(move)
            except ValueError:
                print("!! Geçersiz veya anlaşılamayan hamle. Lütfen tekrar deneyin. !!")
                print("Örnekler: 'e4', 'Nf3' (At f3), 'Qh5' (Vezir h5), 'O-O' (kısa rok)")
                continue
        else:
            print("\nBot düşünüyor...")
            result = engine.play(board, chess.engine.Limit(time=1.0))
            bot_move = result.move
            print(hamleyi_acikla(board, bot_move))
            board.push(bot_move)
    print("\n" + "="*20)
    print("OYUN BİTTİ!")
    print(board.unicode(invert_color=False))
    print(f"Sonuç: {board.result()}")

    if board.is_checkmate():
        kazanan = "Beyaz (Siz)" if board.turn == chess.BLACK else "Siyah (Bot)"
        print(f"Şah Mat! Kazanan: {kazanan}")
    elif board.is_stalemate():
        print("Pat! Oyun berabere.")
    elif board.is_insufficient_material():
        print("Yetersiz materyal. Oyun berabere.")
    elif board.is_seventyfive_moves():
        print("75 hamle kuralı. Oyun berabere.")
    elif board.is_fivefold_repetition():
        print("Beş tekrar kuralı. Oyun berabere.")
    engine.quit()

if __name__ == "__main__":
    main()
