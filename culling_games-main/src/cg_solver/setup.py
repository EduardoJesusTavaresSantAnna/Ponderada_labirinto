from setuptools import setup

package_name = 'cg_solver'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='eduardo',
    maintainer_email='eduardo@todo.todo',
    description='Solucao do labirinto com BFS e DFS',
    license='MIT',
    entry_points={
        'console_scripts': [
            'navegador = cg_solver.navegador:main',
            'mapeador = cg_solver.mapeador:main',
        ],
    },
)
