import time
import webbrowser

import speech_recognition as sr
from gtts import gTTS
import pygame

import wikipedia
import pyjokes

AUDIO_FILE = "fala.mp3"


def speak(texto: str):
    """Fala um texto usando gTTS + pygame (Windows)."""
    try:
        tts = gTTS(text=texto, lang="pt-br")
        tts.save(AUDIO_FILE)

        pygame.mixer.init()
        pygame.mixer.music.load(AUDIO_FILE)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            time.sleep(0.1)

        pygame.mixer.quit()

    except Exception as e:
        print(f"[ERRO speak] {e}")
        print("TTS falhou, mas continuo rodando...")


def listen() -> str:
    """
    Escuta o microfone e retorna o texto em minúsculo.
    Se falhar, retorna "".
    """
    r = sr.Recognizer()

    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=0.6)
        print("🎙️ Ouvindo...")
        audio = r.listen(source, timeout=8, phrase_time_limit=6)

    try:
        texto = r.recognize_google(audio, language="pt-BR")
        return texto.strip().lower()
    except sr.WaitTimeoutError:
        return ""
    except sr.UnknownValueError:
        return ""
    except sr.RequestError:
        return "__ERR_NET__"
    except Exception:
        return ""


def handle_command(cmd: str) -> bool:
    """Retorna True para continuar. False para sair."""
    cmd = cmd.strip().lower()

    # SAIR
    if "sair" in cmd or "fechar" in cmd or "encerrar" in cmd:
        print("Beleza Encerrando agora. Até mais!")
        speak("Beleza Encerrando agora. Até mais!")
        return False

    # HORA
    if "hora" in cmd:
        agora = time.strftime("%H:%M")
        print(f"Agora são {agora}.")
        speak(f"Agora são {agora}.")
        return True

    # DATA
    if "data" in cmd:
        hoje = time.strftime("%d/%m/%Y")
        print(f"Hoje é dia {hoje}.")
        speak(f"Hoje é dia {hoje}.")
        return True

    # PIADA
    if "piada" in cmd:
        piada = pyjokes.get_joke(language="en", category="all")
        speak("Aqui vai uma piada em inglês.")
        speak(piada)
        return True

    # PESQUISAR NO GOOGLE
    if cmd.startswith("pesquisar "):
        termo = cmd.replace("pesquisar ", "", 1).strip()
        if not termo:
            speak("O que você quer pesquisar?")
            return True

        url = f"https://www.google.com/search?q={termo}"
        webbrowser.open(url)
        speak(f"Pesquisando por {termo} no Google.")
        return True

    # WIKIPEDIA
    if cmd.startswith("wikipedia "):
        termo = cmd.replace("wikipedia ", "", 1).strip()
        if not termo:
            speak("Qual assunto você quer na Wikipédia?")
            return True

        try:
            wikipedia.set_lang("pt")
            resumo = wikipedia.summary(termo, sentences=2)
            speak(resumo)
        except Exception:
            speak("Não consegui pegar esse resumo agora. Tente outro termo.")
        return True

    # ABRIR YOUTUBE
    if "abrir youtube" in cmd or "youtube" == cmd:
        webbrowser.open("https://www.youtube.com")
        speak("Abrindo o YouTube.")
        return True

    # fallback
    speak("Calma. comando não reconhecido. Tente: hora, data, piada, pesquisar, wikipedia, abrir youtube, sair.")
    return True


def main():
    speak("Assistente iniciado. Diga um comando.")

    while True:
        cmd = listen()

        if cmd == "__ERR_NET__":
            speak("Estou sem conexão para reconhecer voz. Verifique a internet.")
            time.sleep(1)
            continue

        if cmd:
            print(f"Você disse: {cmd}")
            continuar = handle_command(cmd)
            if not continuar:
                break


if __name__ == "__main__":
    main()
