-- DROP TABLE IF EXISTS agents;
CREATE TABLE IF NOT EXISTS agents(
    symbol TEXT PRIMARY KEY,
    account_id TEXT ,
    token TEXT,
    faction TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- DROP TABLE IF EXISTS requests;
CREATE TABLE IF NOT EXISTS requests(
    agent_symbol TEXT,
    request TEXT,
    response TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- DROP TABLE IF EXISTS factions;
CREATE TABLE IF NOT EXISTS factions(
    symbol TEXT PRIMARY KEY,
    name TEXT ,
    description TEXT,
    headquarters TEXT,
    isRecruiting BOOLEAN
);

-- DROP TABLE IF EXISTS systems;
CREATE TABLE IF NOT EXISTS systems(
    symbol TEXT,
    sectorSymbol TEXT,
    type TEXT,
    x INTEGER,
    y INTEGER,
    constellation TEXT,
    name TEXT
);

-- DROP TABLE IF EXISTS waypoints;
CREATE TABLE IF NOT EXISTS waypoints(
    symbol TEXT,
    systemSymbol TEXT,
    type TEXT,
    x INTEGER,
    y INTEGER,
    faction TEXT,
    isUnderConstruction BOOLEAN
);

-- DROP TABLE IF EXISTS charts;
CREATE TABLE IF NOT EXISTS charts(
    symbol TEXT,
    waypointSymbol TEXT,
    submittedBy TEXT,
    submittedOn TEXT
);

-- DROP TABLE IF EXISTS traits;
CREATE TABLE IF NOT EXISTS traits(
    symbol TEXT PRIMARY KEY,
    name TEXT ,
    description TEXT
);

-- DROP TABLE IF EXISTS entity_traits;
CREATE TABLE IF NOT EXISTS entity_traits(
    symbol TEXT,
    trait TEXT,
    type TEXT,
    FOREIGN KEY(symbol) REFERENCES factions(symbol) ON DELETE CASCADE
    FOREIGN KEY(symbol) REFERENCES waypoints(symbol) ON DELETE CASCADE
);

-- DROP TABLE IF EXISTS orbitals;
CREATE TABLE IF NOT EXISTS orbitals(
    symbol TEXT,
    orbital_symbol TEXT,
    FOREIGN KEY(symbol) REFERENCES waypoints(symbol)
    FOREIGN KEY(orbital_symbol) REFERENCES waypoints(symbol)
);

-- SELECT * FROM sqlite_master;
