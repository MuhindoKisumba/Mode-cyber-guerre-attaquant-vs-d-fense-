# Nouvelle route pour la défense
@app.route("/defense")
def defense():
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    cur.execute("""
        SELECT source_ip
        FROM alerts
        WHERE severity = 'CRITICAL' AND resolved = FALSE
    """)

    rows = cur.fetchall()
    cur.close()
    conn.close()

    return jsonify([{"ip": r[0]} for r in rows])

# Nouvelle route pour simuler les attaques
@app.route("/attacks")
def attacks():
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    cur.execute("""
        SELECT source_ip, country, COUNT(*) 
        FROM logs
        WHERE status = 'FAILED'
        GROUP BY source_ip, country
        ORDER BY COUNT(*) DESC
        LIMIT 10
    """)

    rows = cur.fetchall()
    cur.close()
    conn.close()

    attacks = []

    # Cible de défense (serveur principal)
    target_lat, target_lng = -1.67, 29.23  # Goma approx

    for r in rows:
        ip = r[0]
        country = r[1]
        attack_count = r[2]

        lat, lng, _ = geoip(ip)

        if lat and lng:
            attacks.append({
                "srcLat": lat,
                "srcLng": lng,
                "dstLat": target_lat,
                "dstLng": target_lng,
                "country": country,
                "ip": ip,
                "attack": True
            })

    return jsonify(attacks)
