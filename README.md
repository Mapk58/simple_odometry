### ROS2 нода для публикации одометрии

#### 1. Подготовка среды

В Ubuntu 22.04 (WSL) установлен ROS2 Humble, Ardupilot и все необходимые зависимости для запуска SITL с MAVROS.

Запуск и проверка (в отдельных терминалах):
- Запускаем симулятор, на всякий случай указываем порт явно
    
    `cd ~/ardupilot/ArduCopter && sim_vehicle.py -v ArduCopter -f quad --out=udpout:127.0.0.1:1455` (можно добавить флаг -w для сброса параметров)

- Запускаем маврос, указываем порт из предыдущего пункта
    
    `ros2 launch mavros apm.launch fcu_url:=udp://:14550@127.0.0.1:14555`

- Проверяем, что в `/mavros/state` статус `connected: true`
    
    `ros2 topic echo /mavros/state`

- Отключаем GPS в симуляции, включаем визуальную одометрию, настраиваем Калман-фильтры так, чтобы принимать информацию о положении и скорости из визуальной одометрии. Отключаем EK2, включаем EK3. Перезапускаем, чтобы изменения вступили в силу. Все команды выполняются в первом окне - `sim_vehicle.py`.

    ```
    param set SIM_GPS1_ENABLE 0
    param set AHRS_GPS_USE 0
    param set VISO_TYPE 1
    param set EK3_SRC1_POSXY 6
    param set EK3_SRC1_POSZ 6
    param set EK3_SRC1_VELXY 6
    param set EK3_SRC1_VELZ 6
    param set EK3_SRC1_YAW 6
    param set EK3_ENABLE 1
    param set EK2_ENABLE 0
    reboot
    ```


#### 2. Запуск и проверка рос-ноды

- Переключаемся в наш `ros2_ws/src`, клонируем репозиторий, возвращаемся в `ros2_ws`, собираем через `colcon build --symlink-install`. Обновляем список установленных пакетов через `source install/setup.bash`

- Запускаем через `ros2 run simple_odometry odom_publisher.py`

- В терминале симулятора `sim_vehicle.py` должна появиться информация о наличии внешних данных:
    ```
    AP: ArduCopter V4.7.0-dev (2a9318fe)
    AP: 117fa92b1f6c4f7994ec18e142bb37ed
    AP: Frame: QUAD/PLUS
    AP: EKF3 IMU1 yaw aligned
    AP: EKF3 IMU1 is using external nav data
    AP: EKF3 IMU1 initial pos NED = 0.1,5.0,-2.0 (m)
    AP: EKF3 IMU1 initial vel NED = -0.0,-1.0,-0.1 (m/s)
    AP: EKF3 IMU0 yaw aligned
    AP: EKF3 IMU0 is using external nav data
    AP: EKF3 IMU0 initial pos NED = 0.1,5.0,-2.0 (m)
    AP: EKF3 IMU0 initial vel NED = -0.0,-1.0,-0.1 (m/s)
    ```

- Проверяем наличие и частоту пакетов через `ros2 topic hz /mavros/odometry/out`

- Проверяем валидность координат через `ros2 topic echo /mavros/odometry/out --field pose.pose`

- В соседнем терминале проверяем `ros2 topic echo /mavros/local_position/pose --field pose`, смотрим что координаты меняются в соответствии с тем, что мы подаём (с учётом задержки, изначального смещения и сглаживания)