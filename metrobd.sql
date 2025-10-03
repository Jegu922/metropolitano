CREATE DATABASE IF NOT EXISTS MetropolitanoDB;
USE MetropolitanoDB;


CREATE TABLE Estaciones (
    id_estacion INT AUTO_INCREMENT PRIMARY KEY,
    nombre_estacion VARCHAR(100) NOT NULL,
    capacidad_maxima INT NOT NULL,
    descripcion_ubicacion VARCHAR(255),
    estado ENUM('Activa', 'Inactiva', 'Mantenimiento') DEFAULT 'Activa'
);

CREATE TABLE Sensores (
    id_sensor INT AUTO_INCREMENT PRIMARY KEY,
    id_estacion INT,
    tipo_sensor VARCHAR(50),
    ubicacion_puerta VARCHAR(100),
    estado ENUM('Operativo', 'Fallo', 'Mantenimiento') DEFAULT 'Operativo',
    fecha_instalacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_estacion) REFERENCES Estaciones(id_estacion)
);

CREATE TABLE Registro_Aforo (
    id_registro INT AUTO_INCREMENT PRIMARY KEY,
    id_sensor INT,
    timestamp_evento TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    tipo_evento ENUM('Entrada', 'Salida') NOT NULL,
    conteo_pasajeros INT DEFAULT 1,
    FOREIGN KEY (id_sensor) REFERENCES Sensores(id_sensor)
);

CREATE TABLE Dashboard_Operativo (
    id_dashboard INT AUTO_INCREMENT PRIMARY KEY,
    id_estacion INT,
    aforo_actual INT NOT NULL,
    porcentaje_aforo DECIMAL(5, 2) NOT NULL,
    nivel_congestion ENUM('Bajo', 'Moderado', 'Alto', 'Crítico') NOT NULL,
    ultima_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(id_estacion),
    FOREIGN KEY (id_estacion) REFERENCES Estaciones(id_estacion)
);

CREATE TABLE Alertas (
    id_alerta INT AUTO_INCREMENT PRIMARY KEY,
    id_estacion INT,
    timestamp_alerta TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    nivel_alerta ENUM('Amarilla', 'Roja') NOT NULL,
    descripcion TEXT,
    resuelta BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (id_estacion) REFERENCES Estaciones(id_estacion)
);


CREATE TABLE Buses (
    id_bus INT AUTO_INCREMENT PRIMARY KEY,
    placa VARCHAR(10) UNIQUE NOT NULL,
    capacidad_maxima_pasajeros INT NOT NULL,
    estado ENUM('En Ruta', 'En Estacion', 'Mantenimiento', 'Inactivo') DEFAULT 'Inactivo'
);

CREATE TABLE Rutas (
    id_ruta INT AUTO_INCREMENT PRIMARY KEY,
    nombre_ruta VARCHAR(50) NOT NULL,
    descripcion TEXT
);

CREATE TABLE Tramos_Ruta (
    id_tramo INT AUTO_INCREMENT PRIMARY KEY,
    id_ruta INT,
    id_estacion INT,
    orden_parada INT NOT NULL,
    FOREIGN KEY (id_ruta) REFERENCES Rutas(id_ruta),
    FOREIGN KEY (id_estacion) REFERENCES Estaciones(id_estacion)
);

CREATE TABLE Asignacion_Flujo (
    id_asignacion INT AUTO_INCREMENT PRIMARY KEY,
    id_bus INT,
    id_ruta INT,
    id_estacion_origen INT,
    pasajeros_a_recoger INT NOT NULL,
    timestamp_decision TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    estado_decision ENUM('Pendiente', 'Ejecutada', 'Cancelada') DEFAULT 'Pendiente',
    FOREIGN KEY (id_bus) REFERENCES Buses(id_bus),
    FOREIGN KEY (id_ruta) REFERENCES Rutas(id_ruta),
    FOREIGN KEY (id_estacion_origen) REFERENCES Estaciones(id_estacion)
);

CREATE TABLE Registro_Viaje_Bus (
    id_registro_viaje INT AUTO_INCREMENT PRIMARY KEY,
    id_bus INT,
    id_ruta INT,
    id_estacion INT,
    timestamp_llegada TIMESTAMP NULL,
    timestamp_salida TIMESTAMP NULL,
    pasajeros_recogidos INT DEFAULT 0,
    FOREIGN KEY (id_bus) REFERENCES Buses(id_bus),
    FOREIGN KEY (id_ruta) REFERENCES Rutas(id_ruta),
    FOREIGN KEY (id_estacion) REFERENCES Estaciones(id_estacion)
);


CREATE TABLE Historial_Aforo (
    id_historial INT AUTO_INCREMENT PRIMARY KEY,
    id_estacion INT,
    timestamp_registro TIMESTAMP,
    aforo_promedio INT,
    pico_maximo_aforo INT,
    FOREIGN KEY (id_estacion) REFERENCES Estaciones(id_estacion)
);

CREATE TABLE Reportes (
    id_reporte INT AUTO_INCREMENT PRIMARY KEY,
    tipo_reporte VARCHAR(100),
    fecha_generacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    rango_fechas VARCHAR(100),
    formato_archivo VARCHAR(10),
    ruta_archivo VARCHAR(255)
);


CREATE TABLE Usuarios (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    nombre_usuario VARCHAR(50) NOT NULL UNIQUE,
    contrasena_hash VARCHAR(255) NOT NULL COMMENT 'NUNCA guardar contraseñas en texto plano. Siempre usar un hash (ej: bcrypt).',
    nombre_completo VARCHAR(150),
    estado ENUM('Activo', 'Inactivo') DEFAULT 'Activo',
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
