#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import time
from config import ARCHIVO_ESTADO, ARCHIVO_ERRORES
from youtube import descargar_youtube
from canalyt import descargar_canal
from instagram import descargar_instagram
from tiktok import descargar_tiktok
from facebook import descargar_facebook
from utils import limpiar_nombre

# ─────────────────────────────────────────────────────────────
# 🎨 TÍTULO Y MENÚ PRINCIPAL
# ─────────────────────────────────────────────────────────────
def mostrar_titulo():
    print("=" * 60)
    print("📥 𝗗𝗘𝗦𝗖𝗔𝗥𝗚𝗔𝗗𝗢𝗥 𝗠𝗨𝗟𝗧𝗜𝗥𝗘𝗗 | 𝗩𝗘𝗥𝗦𝗜Ó𝗡 𝗔𝗩𝗔𝗡𝗭𝗔𝗗𝗔")
    print("🎵 YouTube/YT Music → Solo MP3 | 📺 Canales completos | 📸 IG/TikTok/FB → MP4")
    print("=" * 60)
    print()

def mostrar_menu():
    print("🔧 OPCIONES DISPONIBLES:")
    print("  1. Pegar enlace directo (detección automática)")
    print("  2. Salir del programa")
    print()
    print("💡 Soporta: Videos, Listas, Mixes, Canales (@usuario), Reels, Videos")
    print("-" * 60)

# ─────────────────────────────────────────────────────────────
# 🔍 DETECCIÓN AUTOMÁTICA DE PLATAFORMA Y TIPO
# ─────────────────────────────────────────────────────────────
def detectar_plataforma(enlace: str):
    enlace = enlace.lower().strip()

    # 📺 CANALES DE YOUTUBE (USAMOS EL ARCHIVO ESPECIAL)
    if any(x in enlace for x in ["@youtube.com", "/channel/", "/c/", "/user/"]):
        print("✅ Detectado: CANAL DE YOUTUBE")
        return descargar_canal

    # 🎵 TODO LO DEMÁS DE YOUTUBE
    if any(x in enlace for x in ["youtube.com", "youtu.be", "music.youtube.com"]):
        print("✅ Detectado: YouTube / YouTube Music")
        return descargar_youtube

    # 📸 INSTAGRAM
    if "instagram.com" in enlace:
        print("✅ Detectado: Instagram (Reel/Publicación)")
        return descargar_instagram

    # 🎬 TIKTOK
    if "tiktok.com" in enlace or "vm.tiktok.com" in enlace:
        print("✅ Detectado: TikTok")
        return descargar_tiktok

    # 👍 FACEBOOK
    if "facebook.com" in enlace or "fb.watch" in enlace:
        print("✅ Detectado: Facebook")
        return descargar_facebook

    return None

# ─────────────────────────────────────────────────────────────
# 📥 BUCLE PRINCIPAL DE DESCARGA
# ─────────────────────────────────────────────────────────────
def bucle_descargas():
    pendientes = 0
    exitosas = 0
    fallidas = 0

    while True:
        enlace = input("\n🔗 Pegá enlace o escribí 'fin' para salir: \n> ").strip()

        if enlace.lower() in ["fin", "salir", "exit", "2"]:
            break

        if not enlace.startswith(("http://", "https://")):
            print("⚠️ Ingresá un enlace válido (empieza por http/https)")
            continue

        pendientes += 1
        print(f"\n📥 Agregado | Pendientes: {pendientes}")

        funcion = detectar_plataforma(enlace)
        if not funcion:
            print("❌ Plataforma no soportada o enlace inválido")
            fallidas += 1
            continue

        # Ejecutar descarga
        ok, mensaje = funcion(enlace)
        print(f"\n📌 {pendientes} → {mensaje}")

        if ok:
            exitosas += 1
        else:
            fallidas += 1

        # Espera corta entre descargas
        time.sleep(1)

    # ─────────────────────────────────────────────────────────────
    # 📊 RESUMEN FINAL
    # ─────────────────────────────────────────────────────────────
    print("\n" + "=" * 60)
    print("📊 RESUMEN DE LA SESIÓN")
    print(f"🔗 Total procesados: {pendientes}")
    print(f"✅ Exitosos: {exitosas}")
    print(f"❌ Fallidos: {fallidas}")
    print("=" * 60)
    print("\n👋 ¡Listo! Cerrando programa...")

# ─────────────────────────────────────────────────────────────
# 🚀 INICIO DEL PROGRAMA
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    try:
        mostrar_titulo()
        mostrar_menu()
        bucle_descargas()
    except KeyboardInterrupt:
        print("\n\n⚠️ Programa detenido por el usuario")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error grave en el programa: {str(e)[:100]}")
        sys.exit(1)
