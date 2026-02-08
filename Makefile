#Target
all: nodes

#Run the program
nodes:
	python3 nodes.py

#Clean
clean:
	rm -rf __pycache__ *.pyc
