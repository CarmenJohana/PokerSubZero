# **Instructions to execute this project**

Clone the repository and go to the folder PokerSubZero.
If you already have .venv created execute **source .venv/bin/activate** and then you should have something like  **(.venv) youruser@debian:~/PokerSubZero$**.
If it's your first time executing or cloning this repository, install the dependencies by executing the command **pip install -r requirements.txt**.

To execute the game just type: **python3 main.py**.

# Rules of the game

# **PokerSubZero**

PokerSubZero is a betting game for two players, in which each player is dealt one card from a standard 52-card deck. Players wager coins with the goal of winning the pot, either by holding a better card or by causing their opponent to fold.

## **Game elements**

- Players: 2
- Deck: 52 standard cards
- Cards per player: 1
- Initial capital: K coins per player
- Duration: n hands
- Monetary unit: Whole coins
- Maximum number of raises: 3 per hand

## **Order of the cards**

- All cards have a unique value ranking
- The conventional ranking of card values is used, with the ace being the highest-value card.
- The suits also have an established order: diamonds, hearts, spades, and clubs, from highest to lowest.

For the reasons stated above, there will be no ties. 

We can represent the cards as follows:

$$c_1< c_2 < c_3 < ... < c_{52}$$

where $c_1$ is the card with the lowest value and $c_{52}$ is the one with the highest value.

## **How a hand unfolds**

Each hand consists of the following stages:

1. **Dealing:**

First, the deck is shuffled. In this stage, each player receives one private card; therefore, neither player knows their opponent's card.

2. **Opening the betting:**

The player who begins the hand places a bet. They may choose the amout to wager, provided it does not exceed their available funds. Furthermore, the player who initiates the betting alternates from one hand to the next.

3. **Opponent's response:**

The other player may call the bet, raise the bet or fold.

If they raise the bet, the first player must respond to the new wager.

4. **Rules for the continuation of betting:**

- Players may continue to raise and respond.
- A maximum of three raises per hand is permitted.
- Bets must be in whole-number amounts of coins.
- A player cannot bet more money than they have available.
- If a player cannot match a bet, they must fold.

5. **Conclusion of the hand:**

The hand ends when one of the following situations occurs:

- If a player folds, the other player wins the pot.
- If the final bet is matched, the cards are revealed, and the player with the highest-value card wins.

When a player folds, they keep the coins they had not yet wagered. They only lose the coins they had already commited to the pot.

## **Capital and pot**

Each player begins with a finite amount of capital and during a hand, the coins that are wagered become part of the pot.

When the hand ends the winner receives the pot, the loser forfeits the coins they had wagered and the coins that were never wagered remain part of their respective owners' capital.

## **Course of the game**

- A game consists of a maximum of $n$ hands.
- The player who begins the betting alternates between A and B
- At the end of each hand, the cards are collected and reshuffled.
- This process is repeated until all $n$ hands have been played or the game-ending condition we have established is met.


Furthermore, once three raises have been made in a hand, no further raises are permitted, but players may still call or fold.


<img width="1081" height="695" alt="image" src="https://github.com/user-attachments/assets/775fa1b5-31e4-4ba2-b376-e8f29e649a7d" />


<img width="1081" height="695" alt="image" src="https://github.com/user-attachments/assets/a9ace539-92d6-46f4-93f1-23787f481473" />


<img width="1081" height="695" alt="image" src="https://github.com/user-attachments/assets/b1808e2a-535d-40d4-86a3-d0d266039e8b" />
