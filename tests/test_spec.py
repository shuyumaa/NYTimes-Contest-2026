from tower import spec as s


def test_parts_fit_bed():
    assert s.FLOOR_D <= s.BED[0] and s.FLOOR_H <= s.BED[2]


def test_clear_height():
    assert s.FLOOR_H - s.DISC_T >= s.CLEAR_H


def test_stack_height():
    assert s.floor_z(4) + s.FLOOR_H + s.ROOF_H <= 450.0


def test_floor_gap():
    assert s.floor_z(2) - (s.floor_z(1) + s.FLOOR_H) >= s.RUN_GAP


def test_clicks():
    assert [s.click_angle(k) for k in (0, 1, 7)] == [0.0, 45.0, 315.0]


def test_sockets_fit_ring():
    assert s.SOCKET_R + s.SOCKET_D / 2 + 3 <= s.FLOOR_D / 2 - 8  # 8 mm wall
