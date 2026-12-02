#!/bin/bash

POETRY=$(which poetry)

$POETRY env use python3.14
$POETRY install --no-root
