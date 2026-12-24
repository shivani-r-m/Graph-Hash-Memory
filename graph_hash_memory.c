#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_NODES 10
#define MAX_REL 10
#define MAX_STR 100

// --------------------- NODE STRUCTURE -----------------------
typedef struct {
    char id[10];
    char relations[MAX_REL][MAX_STR];
    int relCount;
} Node;

Node graph[MAX_NODES];
int nodeCount = 0;

// --------------------- ADD NODE -----------------------------
void addNode(const char *id) {
    strcpy(graph[nodeCount].id, id);
    graph[nodeCount].relCount = 0;
    nodeCount++;
}

// --------------------- ADD EDGE -----------------------------
void addRelation(const char *src, const char *label, const char *dest) {
    for (int i = 0; i < nodeCount; i++) {
        if (strcmp(graph[i].id, src) == 0) {
            sprintf(graph[i].relations[graph[i].relCount], "%s --> %s", label, dest);
            graph[i].relCount++;
        }
    }
}

// --------------------- DFS -----------------------------
void dfs(const char *start) {
    printf("\nDFS from %s:\n", start);

    for (int i = 0; i < nodeCount; i++) {
        if (strcmp(graph[i].id, start) == 0) {
            for (int j = 0; j < graph[i].relCount; j++) {
                printf("%s --[%s\n", graph[i].id, graph[i].relations[j]);
            }
        }
    }
}

// --------------------- HASH LOOKUP (JSON PARSER) -----------------------------
void loadHashIndex() {
    FILE *fp = fopen("hash_index.json", "r");
    if (!fp) {
        printf("Error: Could not open hash_index.json\n");
        return;
    }

    printf("\n=== HASH LOOKUP TEST ===\n");
    
    char line[500];

    while (fgets(line, sizeof(line), fp)) {
        char key[200], value[20];

        // Extract key-value: "hash": "n1"
        if (sscanf(line, " \"%[^\"]\": \"%[^\"]\"", key, value) == 2) {
            printf("%s  ->  %s\n", key, value);
        }
    }

    fclose(fp);
}

// --------------------- MAIN -----------------------------
int main() {

    // Build Graph
    addNode("n1");
    addNode("n2");
    addNode("n3");

    addRelation("n1", "related_to", "n2");
    addRelation("n1", "supported_by", "n3");

    dfs("n1");
    loadHashIndex();

    return 0;
}
