# Sismo-Simulador-1-Libertad-
Herramienta interactiva en Python que simula la respuesta dinámica de una estructura SDOF ante un pulso sísmico. Permite modificar parámetros físicos vía Tkinter y resuelve la ecuación de movimiento con RK45, mostrando animaciones y gráficos en tiempo real.


# Simulación Sísmica de Estructura SDOF (Masa-Resorte-Amortiguador) 🏗️📉

<img width="657" height="469" alt="image" src="https://github.com/user-attachments/assets/6a66ecd7-7337-4749-a90b-da8a9a388792" />

<img width="751" height="854" alt="image" src="https://github.com/user-attachments/assets/c67012be-b50f-4df0-be1a-ad18a4dad5af" />

<img width="318" height="386" alt="image" src="https://github.com/user-attachments/assets/3ae59e4f-035e-4e09-bcdb-b1fadbd03d80" />


Aplicación interactiva para simular y visualizar el **Movimiento Armónico Simple (MAS)** aplicado a una estructura civil sencilla sometida a una excitación sísmica en la base. El proyecto conecta la teoría de ecuaciones diferenciales con la dinámica estructural computacional.

## 📋 Descripción del Proyecto

Este software modela una barra vertical idealizada con una masa concentrada en su extremo (sistema de un grado de libertad), sometida a una aceleración del suelo tipo **Onda de Ricker**.

El objetivo es permitir a estudiantes e ingenieros visualizar cómo las propiedades físicas ($m, c, k$) afectan la respuesta dinámica (desplazamiento relativo y absoluto) ante un sismo, utilizando métodos numéricos avanzados para la resolución de la ecuación de movimiento.

## 🚀 Características Principales

* **Interfaz Gráfica (GUI):** Construida con `Tkinter`, permite modificar en tiempo real:
    * Masa ($m$).
    * Rigidez ($k$).
    * Amortiguamiento ($c$).
    * Amplitud y frecuencia del pulso sísmico.
* **Solver Numérico:** Utiliza `scipy.integrate.solve_ivp` implementando el método **Runge-Kutta de orden 4** para resolver la EDO con alta precisión.
* **Visualización:**
    * Animación física de la estructura oscilando sobre el suelo en movimiento.
    * Gráficos temporales sincronizados de desplazamiento relativo, desplazamiento del terreno y aceleración.

## 🛠️ Fundamento Matemático

El sistema se rige por la ecuación diferencial de un sistema amortiguado con excitación en la base:

$$m\ddot{w} + c\dot{w} + kw = -m\ddot{x}_g$$

Donde:
* $w(t)$: Desplazamiento relativo ($x(t) - x_g(t)$).
* $x_g(t)$: Desplazamiento del suelo (sismo).
* $\ddot{x}_g$: Aceleración del suelo (Onda de Ricker).

## 💻 Requisitos e Instalación

Para ejecutar este proyecto, necesitas Python instalado y las siguientes librerías científicas:

```bash
pip install numpy matplotlib scipy
