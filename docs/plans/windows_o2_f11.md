# Paso a paso en Windows: datos al día (O2) y horarios de mercado (F11)

Los dos se resuelven con un script, que deja un zip para traer al Mac.

Todo en PowerShell, dentro de la carpeta `Alginvesting`.

1. Mirar que no tengas cambios sin guardar:

   ```
   git status
   ```

2. Traer el código. No uses `git reset --hard`, porque borra los cambios locales:

   ```
   git pull --ff-only
   ```

3. Confirmar que X0 está corriendo. Si no, partirlo y esperar a que termine un ciclo de todos los activos:

   ```
   python scripts/X0_data_supports.py
   ```

4. En otra ventana, armar el zip (puede correr con X0 andando; solo lee):

   ```
   python scripts/windows/o2_f11.py
   ```

   Si al final dice "Faltó", igual trae el zip: yo reviso qué es.

5. Copiar `windows_o2_f11.zip` a la carpeta `Alginvesting` del Mac, sin descomprimirlo, y escribirme: "dejé el zip".

## Si estás en la carpeta de arriba (la que contiene `Alginvesting`)

```
git -C Alginvesting status
git -C Alginvesting pull --ff-only
python Alginvesting\scripts\X0_data_supports.py
python Alginvesting\scripts\windows\o2_f11.py
```

## Lo que reviso con el zip

- O2: instalo los datos (`python scripts/windows/o2_f11.py instalar`, sin borrar la historia de X2 de BTCUSD), actualizo
  esa historia y corro `python scripts/cobertura_datos.py`. Se cierra si no marca nada atrasado.
- X2: veo si sigue actualizándose en Windows (la copia del Mac llega al 2026-11-19).
- F11: comparo los horarios observados con los que salen de las velas. Ahí se sabe si se cierra o faltan días.
