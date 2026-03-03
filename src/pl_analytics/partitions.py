from dagster import StaticPartitionsDefinition

# Three seasons: 2022/23, 2023/24, 2024/25
# football-data.org uses the *start year* of the season as the key
season_partitions = StaticPartitionsDefinition(["2022", "2023", "2024"])
