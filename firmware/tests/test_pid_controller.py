import unittest
from firmware.pid_controller import PG45Encoder, BTS7960Driver, PIDController


class TestRobotTrashSortingPID(unittest.TestCase):
    def test_pg45_encoder_rpm_and_degrees(self) -> None:
        encoder = PG45Encoder(ppr_motor=7.0, gear_ratio=19.2, quadrature_factor=4)
        self.assertAlmostEqual(encoder.counts_per_revolution, 537.6, places=2)
        # 1 putaran penuh (537.6 ticks) dalam 0.5 detik = 120 RPM
        rpm = encoder.ticks_to_rpm(delta_ticks=538, dt=0.5)
        self.assertAlmostEqual(rpm, 120.09, places=1)
        deg = encoder.ticks_to_degrees(total_ticks=269)
        self.assertAlmostEqual(deg, 180.13, places=1)

    def test_bts7960_driver_pwm_and_estop(self) -> None:
        driver = BTS7960Driver(max_pwm=255, deadband=8)
        cmd_fwd = driver.compute_pwm_channels(180.4)
        self.assertEqual(cmd_fwd.rpwm, 180)
        self.assertEqual(cmd_fwd.lpwm, 0)
        self.assertTrue(cmd_fwd.r_en and cmd_fwd.l_en)

        cmd_rev = driver.compute_pwm_channels(-300.0)
        self.assertEqual(cmd_rev.rpwm, 0)
        self.assertEqual(cmd_rev.lpwm, 255)

        cmd_stop = driver.emergency_stop()
        self.assertEqual(cmd_stop.rpwm, 0)
        self.assertEqual(cmd_stop.lpwm, 0)
        self.assertFalse(cmd_stop.r_en or cmd_stop.l_en)

    def test_pid_saturation_and_anti_windup(self) -> None:
        pid = PIDController(
            kp=1.45,
            ki=0.60,
            kd=0.08,
            out_min=-255.0,
            out_max=255.0,
            integral_limit=120.0,
            enable_anti_windup=True,
        )
        # Simulasi motor PG45 tertahan beban berat (stall: measurement=0, setpoint=250 RPM)
        for _ in range(100):
            out = pid.update(setpoint=250.0, measurement=0.0, dt=0.05)
            self.assertLessEqual(out, 255.0)
            self.assertGreaterEqual(out, -255.0)

        # Pastikan integrator tidak membesar tak terbatas (terkunci oleh anti-windup)
        self.assertLessEqual(abs(pid.integral), 120.0)


if __name__ == "__main__":
    unittest.main()
