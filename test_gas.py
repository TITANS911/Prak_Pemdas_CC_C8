from camera_detector import check_gas_status

print('Test check_gas_status:')
print('PPM 50:', check_gas_status(50))
print('PPM 250:', check_gas_status(250))
print('PPM 350:', check_gas_status(350))
