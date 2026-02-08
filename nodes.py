"""
@file nodes.py
@brief Project #1 - TCP/IP Socket Programming
@details Nodes A, B, and C communicate via sockets using conf files.
@author Mark Marchan
@date Sept 21, 2025
"""
import os
import socket
import time

#-----------------Node A------------------#
#Read cconfA.txt
def read_file_a():
    file = open("confA.txt", "r")
    lines = [line.strip() for line in file]

    port = int(lines[0].strip())
    data_line = lines[1]

    data_lines = []
    for line in lines[1:]:
        data_lines.append(line.strip())

    print("Port Number: ", port)
    print("Data Lines:")

    for line in data_lines:
        print("<", line, ">")

    file.close()
    return port, data_lines

#Connect to node b and send the data from confA.txt
def send_a(port, data_lines):
    s = socket.socket()
    while True:
        try:
            s.connect(("localhost", port))
            break
        except ConnectionRefusedError:
            print("Node A is waiting for Node B on port:", port, )
            time.sleep(1)

    #encode all the data lines into bytes becuase sockets can only read in bytes
    for line in data_lines:
        s.sendall((line + "\n").encode())

    #Close connection
    s.sendall(b"stop")
    s.close()

def node_a():
    port, data_lines = read_file_a()
    send_a(port, data_lines)

#-----------------Node B------------------#
#Read confB.txt
def read_file_B():
    file = open("confB.txt", "r")
    lines =  [line.strip() for line in file]

    b_port = int(lines[0].strip())
    c_port = int(lines[1].strip())
    data_line = lines[2]

    data_lines = []
    for line in lines[2:]:
        data_lines.append(line.strip())

    print("Node B is listening to: ",  b_port)
    print("Port Number that node C is listening to: ", c_port)
    print("Node_B Data_Lines:")

    for line in data_lines:
        print("<", line, ">")

    file.close()
    return b_port, c_port, data_lines

#Receive the message from node a
def receive_b(port):
    s = socket.socket()
    try: 
        s.bind(("localhost", port))
        s.listen(1)
        print("Node B is listening on port:", port)

    #if not receive wait until it does 
    except OSError as e:
        print("Error: Node B cannot use the port", port, "-", e)
        return

    connect, addr = s.accept()
    print("Node B: connection from", addr)

    #keep getting the data until it stops
    while True:
        #decodes the bytes receive back in to string 
        data = connect.recv(1000).decode().strip()
        if data == "stop" or not data:
            break
        for line in data.split("\n"):
            if line == "stop" or not line:
                continue
            print("Node B received:", line)

    #Close connection
    connect.close()
    s.close()
    print("Node B: finished")

#send the data from confB.txt to C 
def send_b(port, data_lines):
    s = socket.socket()
    while True:
        try:
            s.connect(("localhost", port))
            break

        #if not receive wait until it does 
        except ConnectionRefusedError:
            print("Node B is waiting for Node C on port:", port)
            time.sleep(1)

    for line in data_lines:
        s.sendall((line + "\n").encode())

    #Close connection
    s.sendall(b"stop")
    s.close()

def node_b():
    b_port, c_port, data_lines = read_file_B()
    receive_b(b_port)
    send_b(c_port, data_lines)

#-----------------Node C------------------#
#Read confC.txt
def read_file_C():
    file = open("confC.txt", "r")
    lines =  [line.strip() for line in file]

    c_port = int(lines[0].strip())

    file.close()
    return c_port

#Receive the data from b 
def receive_c(port):
    s = socket.socket()
    try:
        s.bind(("localhost", port))
        s.listen(1)
        print("Node C is listening on port:", port)

    #if not receive wait until it does 
    except OSError as e:
        print("Error: Node C could not conenct to port", port, "-", e)
        return

    #wait for node B to connect
    connect, addr = s.accept()
    print("Node C: connection from", addr)

    #keep getting the data until it stops
    while True:
        data = connect.recv(1000).decode().strip()
        if data == "stop" or not data:
            break
        for line in data.split("\n"):
            if line == "stop" or not line:
                continue
            print("Node C received:", line)

    #Close connection
    connect.close()
    s.close()
    print("Node C: finished")

def node_c():
    c_port = read_file_C()
    receive_c(c_port)

#-----------------Main------------------#
if __name__ == "__main__":
    #Create node b 
    pid = os.fork()
    if pid == 0:
        node_b()
        os._exit(0)

    #wiat for node b to listen then node a 
    time.sleep(1)

    #create node a
    pid2 = os.fork()
    if pid2 == 0:
        node_a()
        os._exit(0)

    #node c is the parent process 
    node_c()

    #prevent zombies
    os.waitpid(pid, 0)
    os.waitpid(pid2, 0)






